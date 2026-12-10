"""The fixes ruled to M5 (brief M5f of r1-runner-core), each test red at the commit before its
fix: the landing's reads in a made-up repo in a temp folder (its own HOME and git identity)."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_land import Scratch  # noqa: E402

from agentik_runner import land  # noqa: E402


class RequireSha(unittest.TestCase):
    """M5f-R1 (F3): the "already on main" read names the branch, so a tag `main` cannot win."""

    def test_a_sha_on_main_is_refused_with_a_tag_main_behind_it(self):
        s = Scratch()
        self.addCleanup(s.close)
        s.git(s.repo, "tag", "main", "HEAD")
        sha = s.commit(s.repo, "main moves", {"g.txt": "two\n"})
        s.git(s.repo, "branch", "-f", "feat-done", sha)
        with mock.patch.dict(os.environ, s.env, clear=True):
            with self.assertRaises(land.Red) as red:
                land.require_sha(s.repo, "feat-done", sha)
        self.assertEqual((red.exception.step, red.exception.note),
                         ("sha", "%s is already on main" % sha))


if __name__ == "__main__":
    unittest.main()
