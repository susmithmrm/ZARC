"""Strict, bounded I/O helpers for repository evidence tools."""
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import stat
import subprocess
import tempfile
import threading
import time

MAX_ARTIFACT_BYTES = 512 * 1024 * 1024
MAX_SUBPROCESS_OUTPUT = 64 * 1024 * 1024
SUBPROCESS_TIMEOUT = 60


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field: " + key)
        result[key] = value
    return result


def _nonfinite(token):
    raise ValueError("nonfinite JSON number: " + token)


def _finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("nonfinite JSON number: " + token)
    return value


def loads(text):
    return json.loads(text, object_pairs_hook=_unique, parse_constant=_nonfinite,
                      parse_float=_finite_float)


def load(path):
    return loads(read_bytes(path).decode("utf-8"))


def dumps(value, **kwargs):
    kwargs["allow_nan"] = False
    return json.dumps(value, **kwargs)


def _validate_limit(limit):
    if type(limit) is not int or limit < 0:
        raise ValueError("invalid artifact size limit")


class _FileTime(ctypes.Structure):
    _fields_ = [("LowDateTime", ctypes.c_uint32), ("HighDateTime", ctypes.c_uint32)]


class _FileBasicInfo(ctypes.Structure):
    # Windows FILE_BASIC_INFO uses the Microsoft ABI, including on hosts
    # where ctypes would otherwise infer the layout from _pack_.
    _layout_ = "ms"
    _pack_ = 8
    _fields_ = [("CreationTime", _FileTime), ("LastAccessTime", _FileTime),
                ("LastWriteTime", _FileTime), ("ChangeTime", _FileTime),
                ("FileAttributes", ctypes.c_uint32), ("Padding", ctypes.c_uint32)]


def _windows_change_time(descriptor):
    import ctypes.wintypes as wt
    import msvcrt
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetFileInformationByHandleEx.argtypes = [wt.HANDLE, ctypes.c_int,
                                                   ctypes.c_void_p, ctypes.c_uint32]
    kernel.GetFileInformationByHandleEx.restype = wt.BOOL
    info = _FileBasicInfo()
    if not kernel.GetFileInformationByHandleEx(
            msvcrt.get_osfhandle(descriptor), 0, ctypes.byref(info), ctypes.sizeof(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    return info.ChangeTime.LowDateTime, info.ChangeTime.HighDateTime


def _identity(metadata, descriptor=None):
    identity = (metadata.st_dev, metadata.st_ino, metadata.st_size,
                metadata.st_mtime_ns, metadata.st_ctime_ns)
    if descriptor is not None and os.name == "nt":
        return identity + _windows_change_time(descriptor)
    return identity


def _read_flags():
    return (os.O_RDONLY | getattr(os, "O_BINARY", 0) |
            getattr(os, "O_NONBLOCK", 0))


def _read_descriptor(descriptor, limit):
    _validate_limit(limit)
    before = os.fstat(descriptor)
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("not a regular file")
    if before.st_size > limit:
        raise ValueError("artifact exceeds size limit")
    chunks = []
    size = 0
    while True:
        chunk = os.read(descriptor, min(1024 * 1024, limit + 1 - size))
        if not chunk:
            break
        chunks.append(chunk)
        size += len(chunk)
        if size > limit:
            raise ValueError("artifact exceeds size limit")
    if _identity(before, descriptor) != _identity(os.fstat(descriptor), descriptor):
        raise ValueError("artifact changed while reading")
    return b"".join(chunks)


def read_bytes(path, limit=MAX_ARTIFACT_BYTES):
    descriptor = os.open(path, _read_flags())
    try:
        return _read_descriptor(descriptor, limit)
    finally:
        os.close(descriptor)


def read_bytes_confined(root, path, limit=MAX_ARTIFACT_BYTES):
    _validate_limit(limit)
    root = Path(root).resolve(strict=True)
    path = Path(path)
    if not path.is_absolute():
        path = root / path
    flags = _read_flags() | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        opened = os.fstat(descriptor)
        lexical = path.lstat()
        if (not stat.S_ISREG(lexical.st_mode)
                or (opened.st_dev, opened.st_ino) != (lexical.st_dev, lexical.st_ino)):
            raise ValueError("artifact changed while opening: " + str(path))
        resolved = path.resolve(strict=True)
        if not resolved.is_relative_to(root):
            raise ValueError("artifact escapes confined root: " + str(path))
        current = resolved.stat()
        if (opened.st_dev, opened.st_ino) != (current.st_dev, current.st_ino):
            raise ValueError("artifact changed while opening: " + str(path))
        return _read_descriptor(descriptor, limit)
    finally:
        os.close(descriptor)


def sha256_file(path, limit=MAX_ARTIFACT_BYTES):
    _validate_limit(limit)
    descriptor = os.open(path, _read_flags())
    try:
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("not a regular file: " + str(path))
        if before.st_size > limit:
            raise ValueError("artifact exceeds size limit: " + str(path))
        digest = hashlib.sha256()
        size = 0
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                raise ValueError("artifact exceeds size limit: " + str(path))
            digest.update(chunk)
        if _identity(before, descriptor) != _identity(os.fstat(descriptor), descriptor):
            raise ValueError("artifact changed while reading: " + str(path))
        return digest.hexdigest()
    finally:
        os.close(descriptor)


def _metadata(path):
    result = {}
    try:
        info = path.stat()
    except FileNotFoundError:
        return result
    result["mode"] = stat.S_IMODE(info.st_mode)
    if hasattr(os, "getxattr"):
        result["xattrs"] = {name: os.getxattr(path, name)
                            for name in os.listxattr(path, follow_symlinks=False)}
    if os.name == "nt":
        import ctypes.wintypes as wt
        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        advapi.GetFileSecurityW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32,
                                             wt.LPVOID, ctypes.c_uint32,
                                             ctypes.POINTER(wt.DWORD)]
        advapi.GetFileSecurityW.restype = wt.BOOL
        size = wt.DWORD()
        advapi.GetFileSecurityW(str(path), 7, None, 0, ctypes.byref(size))
        buffer = ctypes.create_string_buffer(size.value)
        if not advapi.GetFileSecurityW(str(path), 7, buffer, size, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        result["security"] = buffer.raw[:size.value]
    else:
        result["uid"] = info.st_uid
        result["gid"] = info.st_gid
    return result


def _restore_metadata(path, metadata):
    # New destinations have no metadata to restore. Keep the restrictive
    # permissions assigned by mkstemp rather than inventing ownership.
    if not metadata:
        return
    if "security" in metadata:
        import ctypes.wintypes as wt
        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        advapi.SetFileSecurityW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, wt.LPVOID]
        advapi.SetFileSecurityW.restype = wt.BOOL
        buffer = ctypes.create_string_buffer(metadata["security"])
        if not advapi.SetFileSecurityW(str(path), 7, ctypes.cast(buffer, wt.LPVOID)):
            raise ctypes.WinError(ctypes.get_last_error())
    for name, value in metadata.get("xattrs", {}).items():
        os.setxattr(path, name, value, follow_symlinks=False)
    if os.name != "nt":
        try:
            os.chown(path, metadata["uid"], metadata["gid"])
        except PermissionError:
            current = path.stat()
            if (current.st_uid, current.st_gid) != (metadata["uid"], metadata["gid"]):
                raise
    if "mode" in metadata:
        os.chmod(path, metadata["mode"])


def atomic_write(path, data):
    path = Path(path)
    if path.is_symlink():
        raise ValueError("refusing to replace symlink: " + str(path))
    metadata = _metadata(path)
    if isinstance(data, str):
        data = data.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        _restore_metadata(temporary, metadata)
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


class _BasicLimit(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong),
                ("PerJobUserTimeLimit", ctypes.c_longlong),
                ("LimitFlags", ctypes.c_uint32),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", ctypes.c_uint32),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", ctypes.c_uint32),
                ("SchedulingClass", ctypes.c_uint32)]


class _ExtendedLimit(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", _BasicLimit),
                ("IoInfo", ctypes.c_byte * 48), ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t)]


_JOBS = {}


def _assign_job(process):
    if os.name != "nt":
        return
    import ctypes.wintypes as wt
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    kernel.CreateJobObjectW.restype = ctypes.c_void_p
    kernel.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                               ctypes.c_void_p, ctypes.c_uint]
    kernel.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    kernel.TerminateJobObject.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel.CloseHandle.restype = wt.BOOL
    job = kernel.CreateJobObjectW(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        info = _ExtendedLimit()
        info.BasicLimitInformation.LimitFlags = 0x2000
        if not kernel.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not kernel.AssignProcessToJobObject(job, process._handle):
            raise ctypes.WinError(ctypes.get_last_error())
        ntdll = ctypes.WinDLL("ntdll")
        ntdll.NtResumeProcess.argtypes = [wt.HANDLE]
        ntdll.NtResumeProcess.restype = ctypes.c_long
        status = ntdll.NtResumeProcess(process._handle)
        if status < 0:
            raise OSError(f"cannot resume subprocess: NTSTATUS 0x{status & 0xffffffff:x}")
        _JOBS[process.pid] = job
    except BaseException:
        kernel.CloseHandle(job)
        process.kill()
        process.wait()
        raise


def _kill(process):
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            job = _JOBS.pop(process.pid, None)
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            if job:
                kernel.TerminateJobObject(job, 1)
                kernel.CloseHandle(job)
            if process.poll() is None:
                process.kill()
    except ProcessLookupError:
        pass
    process.wait()


def _release_job(process):
    if os.name == "nt":
        job = _JOBS.pop(process.pid, None)
        if job:
            ctypes.WinDLL("kernel32", use_last_error=True).CloseHandle(job)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def checked_output(command, *, cwd=None, timeout=SUBPROCESS_TIMEOUT,
                   max_output=MAX_SUBPROCESS_OUTPUT, text=False, input_data=None, env=None):
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("invalid subprocess timeout")
    if type(max_output) is not int or max_output < 0:
        raise ValueError("invalid subprocess output limit")
    process = None
    readers = []
    buffers = [bytearray(), bytearray()]
    lock = threading.Lock()
    exceeded = threading.Event()
    errors = []

    def reader(stream, buffer):
        try:
            while True:
                chunk = stream.read1(65536) if hasattr(stream, "read1") else stream.read(65536)
                if not chunk:
                    break
                with lock:
                    total = len(buffers[0]) + len(buffers[1]) + len(chunk)
                    if total > max_output:
                        exceeded.set()
                        return
                    buffer.extend(chunk)
        except (OSError, ValueError) as error:
            errors.append(error)

    with tempfile.TemporaryFile() as input_stream:
        if input_data is not None:
            input_stream.write(input_data)
            input_stream.flush()
            input_stream.seek(0)
        else:
            input_stream = None
        try:
            process = subprocess.Popen(command, cwd=cwd, stdin=input_stream, env=env,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       start_new_session=os.name == "posix",
                                       creationflags=0x4 if os.name == "nt" else 0)
            _assign_job(process)
            for stream, buffer in zip((process.stdout, process.stderr), buffers):
                thread = threading.Thread(target=reader, args=(stream, buffer), daemon=True)
                thread.start()
                readers.append(thread)
            deadline = time.monotonic() + timeout
            while process.poll() is None or any(thread.is_alive() for thread in readers):
                if exceeded.is_set() or time.monotonic() >= deadline:
                    _kill(process)
                    if exceeded.is_set():
                        raise ValueError("subprocess output exceeds limit: " + str(command[0])) from None
                    raise ValueError("subprocess timed out: " + str(command[0])) from None
                try:
                    process.wait(timeout=min(0.05, max(0.001, deadline - time.monotonic())))
                except subprocess.TimeoutExpired:
                    pass
            if exceeded.is_set():
                _kill(process)
                raise ValueError("subprocess output exceeds limit: " + str(command[0]))
            if errors:
                raise OSError("cannot capture subprocess output: " + str(errors[0]))
            output = bytes(buffers[0])
            error = bytes(buffers[1])
            if process.returncode:
                raise subprocess.CalledProcessError(process.returncode, command, stderr=error)
            process.stdout.close()
            process.stderr.close()
            return output.decode("utf-8", errors="replace") if text else output
        except BaseException:
            if process is not None:
                _kill(process)
                for thread in readers:
                    thread.join(timeout=1)
                for stream in (process.stdout, process.stderr):
                    if stream is not None:
                        stream.close()
            raise
        finally:
            if process is not None:
                _release_job(process)
