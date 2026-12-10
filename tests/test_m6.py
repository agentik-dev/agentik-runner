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


class SettleBound(unittest.TestCase):
    """M6-R2 (F14): the wait after the kill is bounded at 2 s, then one note and a return."""

    def test_a_child_that_never_exits_is_left_after_the_kill(self):
        child = FakeChild()
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            land.settle(child)
        self.assertEqual(child.calls, [("wait", 1), ("terminate",), ("wait", 1), ("kill",),
                                       ("wait", 2)])
        self.assertNotIn(("wait", None), child.calls)
        self.assertEqual(err.getvalue(), "land-step: cut: pid 4242 still runs 2 s after its "
                                         "kill; not waited for\n")

    def test_a_child_gone_after_the_kill_writes_no_note(self):
        child = FakeChild(exits_at=2)
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            land.settle(child)
        self.assertEqual(child.calls, [("wait", 1), ("terminate",), ("wait", 1), ("kill",),
                                       ("wait", 2)])
        self.assertEqual(err.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
