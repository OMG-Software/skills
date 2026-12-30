"""Tests for the rules in scan.py that decide what may be merged."""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
        # Ignore the machine's Git configuration: a global hook or signing rule would fail the fixture.
        isolated = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
        isolated.start()
        self.addCleanup(isolated.stop)
        self.origin = Path(tmp.name) / "origin"
        self.clone = Path(tmp.name) / "clone"
        self.git("init", "-q", "-b", "main", str(self.origin), cwd=tmp.name)
        for key, value in (("user.name", "t"), ("user.email", "t@example.com")):
            self.git("config", key, value)
        self.commit("old.rs", "fn old() {\n    y.unwrap();\n}\n")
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

    def drift(self, head="pr"):
        head = self.git("rev-parse", head)
        self.git("update-ref", "refs/pull/1/head", "pr")
        self.git("clone", "-q", str(self.origin), str(self.clone), cwd=self.origin.parent)
        return scan.approval_drift(str(self.clone), 1, head, [("ann", self.approved)])

    def test_a_push_during_the_scan_is_not_compared_instead_of_the_head(self):
        # The fetched ref holds the approved code; the head GitHub reported doesn't.
        head = self.commit("app.rs", "one\ntwo\nFOUR\n")
        self.commit("app.rs", "one\ntwo\nTHREE\n")
        self.assertEqual(self.drift(head), ([], {"ann": 2}))

    def test_a_head_that_was_not_fetched_does_not_carry_the_approval(self):
        self.assertEqual(self.drift("1" * 40), ([], {}))

    def test_diff_findings_read_the_fetched_commit(self):
        self.commit("src.rs", 'fn a() {\n    x.unwrap();\n}\n')
        self.git("mv", "old.rs", "new.rs")  # a rename adds no lines
        self.git("commit", "-q", "-m", "rename")
        self.drift()
        panics, commands = scan.diff_findings("o/r", str(self.clone), 1)
        self.assertEqual((panics, commands), (["src.rs:2: x.unwrap();"], []))

    def test_docs_only_push_carries_the_approval(self):
        self.commit("ROADMAP.md", "done\n")
        self.assertEqual(self.drift(), (["ann"], {}))

    def test_small_code_push_needs_a_second_look(self):
        self.commit("app.rs", "one\ntwo\nFOUR\n")
        self.assertEqual(self.drift(), ([], {"ann": 2}))

    def test_root_docs_push_carries_the_approval(self):
        self.commit("README.md", "docs\n")
        self.assertEqual(self.drift(), (["ann"], {}))

    def test_rebase_carries_the_approval(self):
        self.git("switch", "-q", "main")
        self.commit("app.rs", "zero\none\ntwo\nthree\n")
        self.git("switch", "-q", "-C", "pr", "main")
        self.commit("app.rs", "zero\none\ntwo\nTHREE\n")
        self.assertEqual(self.drift(), (["ann"], {}))

    def test_reordered_lines_do_not_carry_the_approval(self):
        self.approved = self.commit("app.rs", "one\ntwo\ncheck\nact\nthree\n")
        self.commit("app.rs", "one\ntwo\nact\ncheck\nthree\n")
        self.assertEqual(self.drift(), ([], {"ann": 2}))

    def test_an_edit_moved_to_another_place_does_not_carry_the_approval(self):
        def functions(first, second):
            pad = "".join(f"line {i}\n" for i in range(10))
            return f"fn a\nreturn {first}\nend\n{pad}fn b\nreturn {second}\nend\n"
        self.git("switch", "-q", "main")
        self.commit("app.rs", functions(1, 1))
        self.git("switch", "-q", "-C", "pr", "main")
        self.approved = self.commit("app.rs", functions(2, 1))
        self.commit("app.rs", functions(1, 2))
        self.assertEqual(self.drift(), ([], {"ann": 4}))

    def test_code_conflicts_do_not_carry_the_approval(self):
        # Git leaves no markers in these, so the replayed tree can equal a head that picked a side.
        for name, approved, on_main in (("deleted on main", b"one\ntwo\nTHREE\n", None), ("binary", b"\0pr", b"\0main")):
            with self.subTest(name):
                path = self.origin / "app.rs"
                self.git("switch", "-q", "-C", "pr", "main")
                path.write_bytes(approved)
                self.git("commit", "-q", "-am", "approved")
                self.approved = self.git("rev-parse", "HEAD")
                self.git("switch", "-q", "main")
                path.write_bytes(on_main) if on_main else path.unlink()
                self.git("commit", "-q", "-am", "main")
                self.git("switch", "-q", "-C", "pr", "main")
                path.write_bytes(approved)
                self.git("add", "app.rs")
                self.git("commit", "-q", "-m", "rebased")
                self.assertEqual(self.drift(), ([], {}))
                shutil.rmtree(self.clone)
                self.git("switch", "-q", "main")
                self.commit("app.rs", "one\ntwo\nthree\n")

    def test_docs_conflict_carries_the_approval(self):
        self.approved = self.commit("ROADMAP.md", "from the pr\n")
        self.git("switch", "-q", "main")
        self.commit("ROADMAP.md", "from main\n")
        self.git("switch", "-q", "-C", "pr", "main")
        self.commit("ROADMAP.md", "from main\nfrom the pr\n")
        self.commit("app.rs", "one\ntwo\nTHREE\n")
        self.assertEqual(self.drift(), (["ann"], {}))

    def test_mode_change_does_not_carry_the_approval(self):
        self.git("update-index", "--chmod=+x", "app.rs")
        self.git("commit", "-q", "-m", "mode")
        self.assertEqual(self.drift(), ([], {"ann": 1}))

    def test_failed_git_command_does_not_carry_the_approval(self):
        self.commit("ROADMAP.md", "done\n")
        real = scan.git
        for broken in ("merge-tree", "diff-tree"):
            def git(git_dir, *args):
                return subprocess.CompletedProcess(args, 128, "", "fatal") if args[0] == broken else real(git_dir, *args)
            with self.subTest(broken), mock.patch.object(scan, "git", git):
                if self.clone.exists():
                    self.assertEqual(scan.approval_drift(str(self.clone), 1, self.git("rev-parse", "pr"), [("ann", self.approved)]), ([], {}))
                else:
                    self.assertEqual(self.drift(), ([], {}))

    def test_conflicting_files_are_listed(self):
        self.git("switch", "-q", "main")
        self.commit("app.rs", "one\ntwo\n3\n")
        self.drift()
        self.assertEqual(scan.conflict_files(str(self.clone), 1), ["app.rs"])


class AssessmentTests(unittest.TestCase):
    """The flags that keep a PR from being merged, on mocked GitHub answers."""

    def pr(self, **changes):
        pr = {"number": 1, "title": "Fix", "isDraft": False, "baseRefName": "main", "headRefOid": "head",
              "author": {"login": "author"}, "reviews": {"pageInfo": {"hasPreviousPage": False}, "nodes": [review("ann", "APPROVED")]}}
        return {**pr, **changes}

    def detail(self, **changes):
        checks = {"pageInfo": {"hasNextPage": False}, "nodes": [
            {"__typename": "CheckRun", "name": "build", "status": "COMPLETED", "conclusion": "SUCCESS"}]}
        d = {**self.pr(), "body": "", "url": "u", "additions": 1, "deletions": 0, "changedFiles": 1, "mergeable": "MERGEABLE",
             "isCrossRepository": True, "headRefName": "x", "labels": {"pageInfo": {"hasNextPage": False}, "nodes": []},
             "files": {"nodes": [{"path": "app.rs", "additions": 1, "deletions": 0, "changeType": "MODIFIED"}]},
             "reviewThreads": {"pageInfo": {"hasNextPage": False}, "nodes": []},
             "commits_last": {"nodes": [{"commit": {"statusCheckRollup": {"contexts": checks}}}]}}
        return {**d, **changes}

    def flags(self, detail, pr=None):
        with mock.patch.object(scan, "gh_graphql", return_value={"pullRequest": detail}), \
             mock.patch.object(scan, "diff_findings", return_value=([], [])):
            return scan.assess("o/r", "", pr or self.pr())["flags"]

    def test_clean(self):
        self.assertEqual(self.flags(self.detail()), [])

    def test_push_or_review_during_the_scan(self):
        self.assertIn("changed during the scan", self.flags(self.detail(headRefOid="new"))[0])
        reviews = {"pageInfo": {"hasPreviousPage": False}, "nodes": [review("ann", "APPROVED"), review("bob", "CHANGES_REQUESTED")]}
        self.assertEqual(self.flags(self.detail(reviews=reviews)),
                         ["head or reviews changed during the scan (or the fetch failed): rescan", "changes requested by bob"])

    def test_lists_cut_short(self):
        cut = {"pageInfo": {"hasNextPage": True}, "nodes": []}
        checks = {**cut, "nodes": self.detail()["commits_last"]["nodes"][0]["commit"]["statusCheckRollup"]["contexts"]["nodes"]}
        d = self.detail(labels=cut, reviewThreads=cut,
                        reviews={"pageInfo": {"hasPreviousPage": True}, "nodes": [review("ann", "APPROVED")]},
                        commits_last={"nodes": [{"commit": {"statusCheckRollup": {"contexts": checks}}}]})
        self.assertEqual(self.flags(d), ["over 100 reviews, labels, review threads, CI checks: not all were read, check by hand"])

    def test_thread_from_a_deleted_account(self):
        thread = {"isResolved": False, "isOutdated": False, "comments": {"nodes": [{"author": None}]}}
        d = self.detail(reviewThreads={"pageInfo": {"hasNextPage": False}, "nodes": [thread]})
        self.assertEqual(self.flags(d), ["1 unresolved review thread(s) (ghost)"])

    def scan_small_change(self, author="author", fetched="head", **changes):
        """Run main() on one PR with two lines changed since its approval."""
        reviews = {"pageInfo": {"hasPreviousPage": False}, "nodes": [review("ann", "APPROVED", "old")]}
        pr = self.pr(author={"login": author}, reviews=reviews)
        page = {"pullRequests": {"nodes": [pr], "pageInfo": {"hasNextPage": False}}}
        detail = self.detail(author={"login": author}, reviews=reviews, **changes)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "scan.json"
            with mock.patch.object(scan, "gh_graphql", side_effect=[page, {"pullRequest": detail}]), \
                 mock.patch.object(scan, "diff_findings", return_value=([], [])), \
                 mock.patch.object(scan, "approval_drift", return_value=([], {"ann": 2})), \
                 mock.patch.object(scan, "conflict_files", return_value=["app.rs"]), \
                 mock.patch.object(scan, "main_drift", return_value=(0, [])), \
                 mock.patch.object(scan, "git", return_value=subprocess.CompletedProcess([], 0, fetched + "\n", "")), mock.patch.object(sys, "argv", ["scan.py", "--json", str(out)]), \
                 contextlib.redirect_stdout(io.StringIO()):
                scan.main()
            result = json.loads(out.read_text(encoding="utf-8"))
        return {k: len(v) for k, v in result.items() if v}

    def test_small_change_since_approval(self):
        self.assertEqual(self.scan_small_change(), {"small_interdiff": 1})
        self.assertEqual(self.scan_small_change(mergeable="CONFLICTING"), {"small_interdiff": 1})

    def test_fetched_commit_must_be_the_assessed_head(self):
        self.assertEqual(self.scan_small_change(fetched="new"), {"flagged": 1})
        self.assertEqual(self.scan_small_change(fetched=""), {"flagged": 1})

    def test_small_change_does_not_skip_the_exclusions(self):
        self.assertEqual(self.scan_small_change(author=next(iter(scan.BLOCKED_AUTHORS))), {"flagged": 1})
        labels = {"pageInfo": {"hasNextPage": False}, "nodes": [{"name": "feature"}]}
        self.assertEqual(self.scan_small_change(labels=labels), {"flagged": 1})


if __name__ == "__main__":
    unittest.main()
