"""The fixes and tests ruled to M6 (brief M6 of r1-runner-core), each its own commit: a fix's
test red at the commit before it, a test-only ruling's red under a break never committed."""

import io
import subprocess
import unittest
from unittest import mock

from agentik_runner import land


class FakeChild:
    """A child whose `wait` returns at the wait numbered `exits_at` (0 the first) and times
    out at every other; each call is kept in order."""

    pid = 4242

    def __init__(self, exits_at=None):
        self.calls = []
        self.exits_at = exits_at

    def wait(self, timeout=None):
        self.calls.append(("wait", timeout))
        if self.exits_at == sum(1 for c in self.calls if c[0] == "wait") - 1:
            return 0
        raise subprocess.TimeoutExpired("child", timeout)

    def terminate(self):
        self.calls.append(("terminate",))

    def kill(self):
        self.calls.append(("kill",))


class SettleGrace(unittest.TestCase):
    """M6-R1 (M5-N1): a cut gives the child a second before any push."""

    def test_the_first_act_is_a_one_second_wait(self):
        child = FakeChild(exits_at=1)
        land.settle(child)
        self.assertEqual(child.calls, [("wait", 1), ("terminate",), ("wait", 1)])

    def test_a_child_gone_inside_the_grace_gets_no_signal(self):
        child = FakeChild(exits_at=0)
        land.settle(child)
        self.assertEqual(child.calls, [("wait", 1)])


if __name__ == "__main__":
    unittest.main()
