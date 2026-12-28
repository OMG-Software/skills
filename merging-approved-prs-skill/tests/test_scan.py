"""Tests for the rules in scan.py that decide what may be merged."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skill" / "merging-approved-prs" / "scripts"))
import scan  # noqa: E402


def review(login, state, oid="head", association="MEMBER"):
    return {"author": {"login": login}, "state": state, "commit": {"oid": oid}, "authorAssociation": association}


def approval(*reviews):
    return scan.approval_state({"author": {"login": "author"}, "headRefOid": "head", "reviews": {"nodes": list(reviews)}})


class ApprovalTests(unittest.TestCase):
    def test_approval_on_head_and_on_an_older_commit(self):
        self.assertEqual(approval(review("ann", "APPROVED"), review("bob", "APPROVED", "old")),
                         (["ann"], [("bob", "old")], []))

    def test_author_and_outsiders_do_not_count(self):
        self.assertEqual(approval(review("author", "APPROVED"), review("eve", "APPROVED", association="NONE")),
                         ([], [], []))

    def test_last_verdict_wins_and_comments_do_not_replace_it(self):
        self.assertEqual(approval(review("ann", "APPROVED"), review("ann", "COMMENTED")), (["ann"], [], []))
        self.assertEqual(approval(review("ann", "APPROVED"), review("ann", "CHANGES_REQUESTED")), ([], [], ["ann"]))
        self.assertEqual(approval(review("ann", "APPROVED"), review("ann", "DISMISSED")), ([], [], []))


class CiTests(unittest.TestCase):
    def state(self, *contexts):
        return scan.ci_state({"commits_last": {"nodes": [{"commit": {"statusCheckRollup": {"contexts": {"nodes": list(contexts)}}}}]}})

    def run_(self, name, conclusion, status="COMPLETED"):
        return {"__typename": "CheckRun", "name": name, "status": status, "conclusion": conclusion}

    def test_states(self):
        ok = self.run_("build", "SUCCESS")
        self.assertEqual(self.state(ok), ("green", []))
        self.assertEqual(self.state(ok, self.run_("test", None, "IN_PROGRESS")), ("pending", ["test"]))
        self.assertEqual(self.state(ok, self.run_("test", "FAILURE")), ("red", ["test"]))
        self.assertEqual(self.state(ok, self.run_("SonarCloud Scan", "FAILURE")), ("green", []))

    def test_no_checks_is_not_green(self):
        self.assertEqual(scan.ci_state({"commits_last": {"nodes": [{"commit": {"statusCheckRollup": None}}]}}), ("none", []))


class GitTests(unittest.TestCase):
    """Carried approvals and conflicts, on a scratch origin and clone."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.origin = Path(tmp.name) / "origin"
        self.clone = Path(tmp.name) / "clone"
        self.git("init", "-q", "-b", "main", str(self.origin), cwd=tmp.name)
        for key, value in (("user.name", "t"), ("user.email", "t@example.com"), ("commit.gpgsign", "false")):
            self.git("config", key, value)
        self.commit("app.rs", "one\ntwo\nthree\n")
        self.git("switch", "-q", "-c", "pr")
        self.approved = self.commit("app.rs", "one\ntwo\nTHREE\n")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.origin, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, path, text):
        (self.origin / path).write_text(text, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-q", "-m", path)
        return self.git("rev-parse", "HEAD")

    def drift(self):
        self.git("update-ref", "refs/pull/1/head", "pr")
        self.git("clone", "-q", str(self.origin), str(self.clone), cwd=self.origin.parent)
        return scan.approval_drift(str(self.clone), 1, [("ann", self.approved)])

    def test_docs_only_push_carries_the_approval(self):
        self.commit("ROADMAP.md", "done\n")
        self.assertEqual(self.drift(), (["ann"], {}))

    def test_small_code_push_needs_a_second_look(self):
        self.commit("app.rs", "one\ntwo\nFOUR\n")
        self.assertEqual(self.drift(), ([], {"ann": 2}))

    def test_conflicting_files_are_listed(self):
        self.git("switch", "-q", "main")
        self.commit("app.rs", "one\ntwo\n3\n")
        self.drift()
        self.assertEqual(scan.conflict_files(str(self.clone), 1), ["app.rs"])


if __name__ == "__main__":
    unittest.main()
