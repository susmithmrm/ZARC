"""Collect build provenance; inventory is not a complete dependency SBOM or approval."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import re
import stat

from evidence_io import (MAX_SUBPROCESS_OUTPUT, atomic_write, checked_output, dumps,
                         read_bytes, read_bytes_confined)


def file_record(root,path):
    p=path.resolve(strict=True)
    if not p.is_relative_to(root.resolve()) or not p.is_file():
        raise ValueError("artifact outside build root or not a file")
    raw=read_bytes_confined(root,p)
    return {"path":p.relative_to(root.resolve()).as_posix(),
            "sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}

def source_record(root,name):
    path=root/name
    if path.is_symlink():
        raw=os.fsencode(os.readlink(path))
        return {"path":Path(name).as_posix(),"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
    return file_record(root,path)

def is_build_artifact(path):
    return path.is_file() and (path.name in {"CMakeCache.txt",".config","zephyr.dts","zephyr.map","zephyr.elf",
        "zephyr.hex","zephyr.bin","ctest.xml","twister.json","twister.log","build.ninja","libapp.a","zarc_manifest.h"}
        or path.name.startswith("CMakeCCompiler.") or path.name.startswith("CMakeCXXCompiler.")
        or path.name.startswith(("zarc_","libzarc_")) and path.suffix in {"",".exe",".lib",".a"})


def _head_blobs(root):
    tree=checked_output(["git","-C",str(root),"ls-tree","-r","-z","HEAD"])
    entries=[]
    for record in tree.split(b"\0"):
        if not record:continue
        metadata,path=record.split(b"\t",1)
        mode,kind,sha=metadata.split()
        if kind!=b"blob":raise ValueError("unsupported tracked Git object")
        entries.append((path,mode,sha.decode("ascii")))
    if not entries:raise ValueError("empty Git tree")
    batch=checked_output(["git","-C",str(root),"cat-file","--batch"],
                         input_data=b"".join(sha.encode("ascii")+b"\n" for _,_,sha in entries),
                         max_output=MAX_SUBPROCESS_OUTPUT)
    blobs={};offset=0
    for path,mode,sha in entries:
        end=batch.find(b"\n",offset)
        if end<0:raise ValueError("truncated Git blob header")
        header=batch[offset:end].split()
        if len(header)!=3 or header[0].decode("ascii")!=sha or header[1]!=b"blob":
            raise ValueError("invalid Git blob header")
        size=int(header[2]);offset=end+1
        blobs[path]=(mode,sha,batch[offset:offset+size]);offset+=size
        if batch[offset:offset+1]!=b"\n":raise ValueError("truncated Git blob")
        offset+=1
    if offset!=len(batch):raise ValueError("unexpected Git batch output")
    return blobs

def _tracked_tags(root):
    result={}
    raw=checked_output(["git","-C",str(root),"ls-files","-v","-z"])
    for record in raw.split(b"\0"):
        if not record:continue
        if len(record)<3 or record[1:2]!=b" ":raise ValueError("invalid Git index record")
        result[record[2:]]=record[:1]
    return result

def _tracked_index(root):
    result={}
    raw=checked_output(["git","-C",str(root),"ls-files","-s","-z"])
    for record in raw.split(b"\0"):
        if not record:continue
        metadata,path=record.split(b"\t",1)
        mode,sha,stage=metadata.split()
        if stage!=b"0" or path in result:raise ValueError("unmerged or duplicate index entry")
        result[path]=(mode,sha.decode("ascii"))
    return result

def _source_state(root):
    root=root.resolve()
    def git(*args):
        return checked_output(["git","-C",str(root),*args])
    commit=git("rev-parse","--verify","HEAD^{commit}").decode("ascii").strip()
    if not re.fullmatch(r"[0-9a-f]{40}",commit):
        raise ValueError("invalid source revision")
    tags=_tracked_tags(root);index=_tracked_index(root);blobs=_head_blobs(root)
    changes=git("status","--porcelain","--untracked-files=no").decode("utf-8",errors="replace")
    state=(commit,tags,index,blobs,changes)
    clean=set(tags)==set(blobs) and set(index)==set(blobs) and all(tag==b"H" for tag in tags.values())
    check_executable=os.name!="nt" or git("config","--bool","core.filemode").strip()==b"true"
    source=[]
    if clean:
        for name,(mode,sha,committed) in blobs.items():
            if index[name]!=(mode,sha):
                clean=False;break
            if mode not in (b"100644",b"100755",b"120000"):
                clean=False;break
            path=root/os.fsdecode(name)
            if mode==b"120000":
                if not path.is_symlink():
                    clean=False;break
                working=os.fsencode(os.readlink(path))
            else:
                if path.is_symlink() or not path.is_file():
                    clean=False;break
                if check_executable and bool(path.stat().st_mode & 0o111)!=(mode==b"100755"):
                    clean=False;break
                working=read_bytes_confined(root,path)
            if working!=committed:
                if mode==b"120000" or b"\0" in working or b"\0" in committed:
                    clean=False;break
                try:
                    working.decode("utf-8");committed.decode("utf-8")
                except UnicodeDecodeError:
                    clean=False;break
                if working.replace(b"\r\n",b"\n")!=committed.replace(b"\r\n",b"\n"):
                    clean=False;break
            source.append({"path":os.fsdecode(name),"sha256":hashlib.sha256(committed).hexdigest(),
                           "bytes":len(committed)})
    final=(git("rev-parse","--verify","HEAD^{commit}").decode("ascii").strip(),
           _tracked_tags(root),_tracked_index(root),_head_blobs(root),
           git("status","--porcelain","--untracked-files=no").decode("utf-8",errors="replace"))
    if final!=state:
        raise ValueError("Git identity changed during source inventory")
    return state[0],changes,clean,source


def tracked_source_clean(root):
    return _source_state(root)[2]

def inventory(root,build_dir,configuration):
    root=root.resolve()
    build_dir=build_dir.resolve()
    if not build_dir.is_relative_to(root):
        raise ValueError("build directory must be in checkout")
    commit,changes,clean,source=_source_state(root)
    artifacts=[]
    for p in sorted(build_dir.rglob("*")):
        if is_build_artifact(p):
            artifacts.append(file_record(root,p))
    if not artifacts:
        raise ValueError("no build outputs found")
    return {"schema":1,"configuration":configuration,"commit":commit,
        "tracked_source_clean":clean,"tracked_checkout_status":changes,
        "host":platform.platform(),"python":platform.python_version(),"source":source,"build_artifacts":artifacts,
        "scope":"candidate provenance and tracked-source inventory; external dependency and license review required"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path.cwd())
    p.add_argument("--build",type=Path,required=True)
    p.add_argument("--configuration",required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    record=inventory(a.root,a.build,a.configuration)
    atomic_write(a.out,dumps(record,indent=2,sort_keys=True)+"\n")
    if not record["tracked_source_clean"]:
        raise SystemExit("tracked source modified; evidence not admissible:\n"+record["tracked_checkout_status"])

if __name__=="__main__":
    main()
