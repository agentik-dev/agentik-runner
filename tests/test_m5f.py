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


PACKAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "agentik_runner")
STEPS = {"at", "Red", "land.Red"}    # a step's name, "main", is no spelling of the branch


def strays(name):
    """The string constants `main` and `refs/heads/main` in a module, outside the two
    definitions and a step's name (the first argument of `at` or `Red`): (line, value) each."""
    import ast
    tree = ast.parse(open(os.path.join(PACKAGE, name), encoding="utf-8").read())
    kept = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and [getattr(t, "id", "") for t in node.targets] in (
                ["MAIN"], ["MAIN_NAME"]):
            kept.add(id(node.value))
        if isinstance(node, ast.Call) and node.args and \
                (getattr(node.func, "id", "") in STEPS or getattr(node.func, "attr", "") == "Red"):
            kept.add(id(node.args[0]))
    return [(node.lineno, node.value) for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value in ("main", "refs/heads/main")
            and id(node) not in kept]


class Spelling(unittest.TestCase):
    """M5f-R2 (F4): one constant for the landing branch's ref, one for its short name."""

    def test_the_two_constants(self):
        self.assertEqual((land.MAIN, land.MAIN_NAME), ("refs/heads/main", "main"))

    def test_no_other_spelling_in_land_or_train(self):
        self.assertEqual({name: strays(name) for name in ("land.py", "train.py")},
                         {"land.py": [], "train.py": []})


if __name__ == "__main__":
    unittest.main()
