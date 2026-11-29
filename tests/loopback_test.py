"""Deterministic scenario replay across independent desktop processes."""
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests" / "host"))
from process_readiness import start_controller

def scenario(controller_command, broker_command):
    controller = start_controller([controller_command, "101"])
    try:
        port = str(controller.port)

        def broker(action):
            return subprocess.run([broker_command, port, action], capture_output=True,
                                  text=True, timeout=4, check=False)

        first = broker("snapshot")
        if first.returncode != 0 or first.stdout.strip() != "SNAPSHOT 1 1":
            raise AssertionError(first)
        accepted = broker("on")
        if accepted.returncode != 0 or accepted.stdout.strip() != "ACCEPTED":
            raise AssertionError(accepted)
        # Broker has exited. Controller must finish using its own virtual device.
        deadline = time.monotonic() + 5
        while True:
            second = broker("snapshot")
            if second.returncode == 0:
                if second.stdout.strip() != "SNAPSHOT 2 1":
                    raise AssertionError(second)
                break
            if second.returncode != 3 or time.monotonic() >= deadline:
                raise AssertionError(second)
            time.sleep(0.05)
        if controller.process.poll() is not None:
            raise AssertionError("controller exited before observation")
        # Port, session, and wall-clock timing are intentionally excluded.
        return (first.stdout.strip(), accepted.stdout.strip(), second.stdout.strip())
    finally:
        controller.close()


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 2:
        raise SystemExit("usage: loopback_test.py CONTROLLER BROKER")
    first_run = scenario(*arguments)
    second_run = scenario(*arguments)
    if first_run != second_run:
        raise AssertionError((first_run, second_run))
    print("Repeated virtual ECU scenario produced identical observations")


if __name__ == "__main__":
    main()
