"""Rehearse worker admission on a private Unix socket and a disposable AOF."""

import argparse
import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4


AI_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AI_ROOT))

from studyweave_ai.admission import AdmissionBlocked, AdmissionRequest, BlockedReason
from studyweave_ai.redis_admission import ClaimConflict, RedisAdmissionController, RedisAdmissionLease


class RedisCli:
    def __init__(self, executable, socket):
        self.socket = str(socket)
        self.executable = executable

    def call(self, *args):
        return subprocess.check_output(
            [self.executable, "--raw", "-s", self.socket, *args], text=True, timeout=3
        ).strip()

    def eval(self, script, count, *args):
        return self.call("EVAL", script, str(count), *args)


@contextmanager
def private_redis(executable, client, folder):
    start = [
        executable, "--port", "0", "--unixsocket", client.socket, "--unixsocketperm", "700",
        "--dir", str(folder), "--save", "", "--appendonly", "yes", "--appendfsync", "always",
    ]
    process = subprocess.Popen(start, stdout=subprocess.DEVNULL)
    try:
        deadline = monotonic() + 5
        while monotonic() < deadline and process.poll() is None:
            check = subprocess.run(
                [client.executable, "-s", client.socket, "PING"], capture_output=True, timeout=1
            )
            if check.returncode == 0 and check.stdout.strip() == b"PONG":
                yield
                return
            sleep(0.05)
        raise RuntimeError("The private Redis fixture did not start")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--redis-server", default="redis-server")
    parser.add_argument("--redis-cli", default="redis-cli")
    options = parser.parse_args()
    if os.name != "posix":
        parser.error("The fixture requires a POSIX Unix socket")
    subprocess.run([options.redis_server, "--version"], check=True)
    with TemporaryDirectory(prefix="sw-redis-test-") as path:
        folder = Path(path)
        client = RedisCli(options.redis_cli, folder / "lease.sock")
        controller = RedisAdmissionController(client, scheduler_id="studyweave-aof-test", generation=uuid4())
        with private_redis(options.redis_server, client, folder):
            subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                cwd=AI_ROOT, check=True, env={
                    **os.environ,
                    "STUDYWEAVE_TEST_REDIS_SOCKET": client.socket,
                    "STUDYWEAVE_TEST_REDIS_CLI": client.executable,
                },
            )
            assert controller.initialize_empty()
            task = AdmissionRequest(project_id="synthetic", task_id="task", repository_id="repo",
                                    worktree=folder / "tree")
            retired_claim, live_claim = uuid4(), uuid4()
            retired = controller.acquire(task, claim_id=retired_claim, worktree_namespace="fixture")
            assert isinstance(retired, RedisAdmissionLease) and controller.release(retired)
            live = controller.acquire(task, claim_id=live_claim, worktree_namespace="fixture")
            assert isinstance(live, RedisAdmissionLease)
            assert client.call("PTTL", "studyweave:{studyweave-aof-test}:admission") == "-1"

        with private_redis(options.redis_server, client, folder):
            assert not controller.initialize_empty()
            assert controller.acquire(task, claim_id=live_claim, worktree_namespace="fixture") == AdmissionBlocked(
                BlockedReason.TASK_ACTIVE
            )
            try:
                controller.acquire(task, claim_id=retired_claim, worktree_namespace="fixture")
            except ClaimConflict:
                pass
            else:
                raise AssertionError("A retired claim was accepted after AOF restart")
            assert controller.release(live)
            replacement = controller.acquire(task, claim_id=uuid4(), worktree_namespace="fixture")
            assert isinstance(replacement, RedisAdmissionLease) and replacement.fence > live.fence
        print("AOF restart rehearsal passed")


if __name__ == "__main__":
    main()
