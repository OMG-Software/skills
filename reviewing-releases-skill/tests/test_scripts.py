"""Runs inventory.sh on a scratch repository with a fake gh, then plans it with args.py."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "skill" / "reviewing-releases" / "scripts"

# Answers the two calls inventory.sh makes per pull request, from files in $FAKE_GH.
FAKE_GH = """#!/usr/bin/env bash
for a in "$@"; do
  case "$a" in
    repos/*/pulls/*/reviews) n=${a%/reviews}; cat "$FAKE_GH/${n##*/}.approved"; exit;;
    repos/*/pulls/*) printf 'ann\\tPR %s\\n' "${a##*/}"; exit;;
  esac
done
exit 1
"""


class InventoryAndPlanTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Ignore the machine's Git configuration: a global hook or signing rule would fail the fixture.
        isolated = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
        isolated.start()
        self.addCleanup(isolated.stop)
        self.tmp = Path(tmp.name)
        self.repo = self.tmp / "repo"
        self.work = self.tmp / "work"
        self.bin = self.tmp / "bin"
        self.work.mkdir()
        self.bin.mkdir()
        (self.bin / "gh").write_text(FAKE_GH, encoding="utf-8")
        (self.bin / "gh").chmod(0o755)
        self.git("init", "-q", "-b", "main", str(self.repo), cwd=self.tmp)
        for key, value in (("user.name", "t"), ("user.email", "t@example.com")):
            self.git("config", key, value)
        self.start = self.commit("README.md", "start\n")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, path, text):
        (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / path).write_text(text, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-q", "-m", f"change {path}")
        return self.git("rev-parse", "HEAD")

    def pull_request(self, number, changes, approve):
        """Merge a PR with one commit per change, approved at commit index `approve` (None: never)."""
        self.git("switch", "-q", "-c", f"pr-{number}", "main")
        shas = [self.commit(path, text) for path, text in changes]
        (self.tmp / f"{number}.approved").write_text("" if approve is None else shas[approve] + "\n", encoding="utf-8")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge pull request #{number} from x", f"pr-{number}")

    def test_drift_and_plan(self):
        self.pull_request(1, [("crates/a/lib.rs", "1\n")], 0)
        self.pull_request(2, [("crates/a/lib.rs", "2\n"), ("crates/b/lib.rs", "2\n")], 0)
        self.pull_request(3, [("docs/guide.md", "3\n")], None)
        end = self.commit("crates/c/lib.rs", "direct\n")

        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "FAKE_GH": str(self.tmp)}
        r = subprocess.run([str(SCRIPTS / "inventory.sh"), self.start, end, str(self.work / "files.tsv"), "o/r"],
                           cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        (self.work / "inventory.tsv").write_text(r.stdout, encoding="utf-8")
        rows = list(csv.DictReader(r.stdout.splitlines(), delimiter="\t"))
        self.assertEqual([(row["kind"], row["drift"], row["own_unreviewed"]) for row in rows], [
            ("pr", "none", "-"), ("pr", "after-approval", "1"), ("pr", "no-approval", "-"), ("direct", "no-approval", "-")])

        r = subprocess.run([sys.executable, str(SCRIPTS / "args.py"), str(self.work), "o/r", str(self.repo), self.start, end, "red: build failed"],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads(r.stdout)
        self.assertEqual(plan, json.loads((self.work / "args.json").read_text(encoding="utf-8")))
        self.assertEqual(plan["ci"], "red: build failed")
        # One batch of code drift, one of docs drift, and one cluster for the path PRs 1 and 2 share.
        self.assertEqual([(j["step"], j["model"]) for j in plan["jobs"]], [(3, "opus"), (3, "sonnet"), (4, "opus")])
        scopes = [(self.work / "scopes" / f"{j['label']}.md").read_text(encoding="utf-8") for j in plan["jobs"]]
        self.assertIn("#2 by ann", scopes[0])
        self.assertNotIn("#1 by ann", scopes[0])
        self.assertIn("#3 by ann", scopes[1])
        self.assertIn("- crates/a/lib.rs: #1, #2", scopes[2])

    def test_plan_needs_the_ci_result(self):
        for ci in ([], ["red"], ["failed"]):
            r = subprocess.run([sys.executable, str(SCRIPTS / "args.py"), str(self.work), "o/r", str(self.repo), "a", "b", *ci],
                               capture_output=True, text=True, timeout=60)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("Usage:", r.stderr)

    def test_padded_counts_are_not_drift(self):
        # macOS's wc pads its counts. A PR that only merged main after approval has no drift.
        (self.bin / "wc").write_text('#!/bin/sh\nprintf "%8d\\n" "$(cat | grep -c "")"\n', encoding="utf-8")
        (self.bin / "wc").chmod(0o755)
        self.git("switch", "-q", "-c", "pr-1")
        approved = self.commit("a.rs", "1\n")
        (self.tmp / "1.approved").write_text(approved + "\n", encoding="utf-8")
        self.git("switch", "-q", "main")
        self.commit("b.rs", "1\n")
        self.git("switch", "-q", "pr-1")
        self.git("merge", "-q", "--no-edit", "main")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "Merge pull request #1 from x", "pr-1")
        env = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "FAKE_GH": str(self.tmp)}
        r = subprocess.run([str(SCRIPTS / "inventory.sh"), self.start, "main", str(self.work / "files.tsv"), "o/r"],
                           cwd=self.repo, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = {row["pr"]: row["drift"] for row in csv.DictReader(r.stdout.splitlines(), delimiter="\t")}
        self.assertEqual(rows["1"], "none")


if __name__ == "__main__":
    unittest.main()
