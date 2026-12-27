#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'tests'

cat > 'client.py' <<'FIXTURE'
class Client:
    def __init__(self, send, attempts=3):
        self.send = send
        self.attempts = attempts

    def call(self, request):
        for attempt in range(self.attempts):
            try:
                return self.send(request)
            except TimeoutError:
                self.send.close()
        raise TimeoutError
FIXTURE

cat > 'tests/test_client.py' <<'FIXTURE'
from client import Client


def test_closes_before_a_retry():
    events = []

    class Send:
        def __call__(self, request):
            events.append("send")
            if len(events) < 3:
                raise TimeoutError
            return "ok"

        def close(self):
            events.append("close")

    assert Client(Send()).call("x") == "ok"
    assert events == ["send", "close", "send"]
FIXTURE

commit() {
  git add -A
  git -c user.name=Dev -c user.email=dev@example.com -c commit.gpgsign=false commit -q -m "$1"
}
git init -q
git checkout -q -B main
commit 'Close the connection before each retry'
git tag good
git checkout -q -b refactor-retry

cat > 'NOTES.md' <<'FIXTURE'
# What went wrong

- Monday: moved the retry logic out of `client.py`; two tests failed.
- Tuesday: changed the tests to match; four other tests failed.
- Wednesday: added a flag to switch the old path back on. Now nothing passes.
- Learned: `Client.close()` must run before a retry, and the timeout is per attempt, not per call.
- The commit tagged `good` was the last one with every test green.
FIXTURE

cat > 'client.py' <<'FIXTURE'
import time

USE_OLD_PATH = None


class Client:
    def __init__(self, send, attempts=3):
        self.send = send
        self.attempts = attempts

    def call(self, request):
        if USE_OLD_PATH:
            return self._old(request)
        for attempt in range(self.attempts):
            try:
                return self.send(request)
            except TimeoutError:
                time.sleep(attempt)
FIXTURE

commit 'Move the retry logic, add a flag for the old path'
