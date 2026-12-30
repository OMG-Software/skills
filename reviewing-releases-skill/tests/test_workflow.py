"""Runs the workflow in Node with fake agents, and checks what it returns."""
from __future__ import annotations

import json
import shutil
import subprocess
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[1] / "skill" / "reviewing-releases" / "workflows" / "reviewing-releases.js"

# answers maps an agent's label to its result; null is an agent that failed.
HARNESS = """
const { args, answers } = JSON.parse(require('fs').readFileSync(0, 'utf8'))
const asked = []
const agent = async (prompt, { label }) => {
  asked.push(label)
  if (label in answers) return answers[label]
  if (label === 'areas') return { areas: [{ area: 'Sync', pathspecs: ['sync/'], security: true }], lowRisk: [] }
  if (label === 'duplicates') return { duplicates: [] }
  if (label === 'match-issues') return { matches: [] }
  if (label.startsWith('verify-')) return { verdict: 'confirmed', citations: 'x' }
  return { findings: [], coverage: 'all' }
}
const phase = () => {}, log = () => {}
const run = async () => { %s }
run().then(result => console.log(JSON.stringify({ result, asked })))
"""


def finding(severity, line, claim="a"):
    return {"severity": severity, "file": "a.rs", "line": line, "claim": claim, "scenario": "s", "fix": "f"}


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class WorkflowTests(unittest.TestCase):
    def run_workflow(self, ci="green", **answers):
        answers = {k.replace("_", "-"): v for k, v in answers.items()}
        script = HARNESS % WORKFLOW.read_text(encoding="utf-8").replace("export const meta", "const meta", 1)
        args = {"repo": "o/r", "repoPath": "/r", "from": "a", "to": "b", "ci": ci, "workdir": "/w", "summary": "",
                "jobs": [{"step": 3, "label": "drift-1", "model": "opus"}]}
        r = subprocess.run(["node", "-e", script], input=json.dumps({"args": args, "answers": answers}),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        return out["result"], out["asked"]

    def reviewed(self, *findings):
        return {"findings": list(findings), "coverage": "all"}

    def test_clean_range_ships(self):
        result, asked = self.run_workflow()
        self.assertEqual((result["verdict"], result["failedReviewers"], result["findings"]), ("Ship", [], []))
        self.assertIn("hotspot-sync-blind", asked)

    def test_red_ci_holds_the_release(self):
        result, _ = self.run_workflow(ci="red: build failed")
        self.assertEqual(result["verdict"], "Hold")
        self.assertIn("build failed", result["findings"][0]["claim"])
        self.assertEqual(result["verification"]["sent"], 0)

    def test_failed_reviewer_is_named_and_never_ships(self):
        for label in ("drift-1", "sweeps", "claims", "areas", "hotspot-sync", "hotspot-sync-blind"):
            with self.subTest(label):
                result, _ = self.run_workflow(**{label: None})
                self.assertEqual((result["verdict"], result["failedReviewers"]), ("Incomplete", [label]))
                self.assertIn("FAILED", next(c["coverage"] for c in result["coverage"] if c["label"] == label))

    def test_confirmed_p1_outranks_a_failed_reviewer(self):
        result, _ = self.run_workflow(drift_1=self.reviewed(finding("P1", 5)), sweeps=None)
        self.assertEqual(result["verdict"], "Hold")

    def test_failed_verifier_is_incomplete(self):
        result, _ = self.run_workflow(drift_1=self.reviewed(finding("P2", 5)), **{"verify-a.rs-5": None})
        self.assertEqual((result["verdict"], result["failedReviewers"]), ("Incomplete", ["verify a.rs:5"]))

    def test_close_but_different_findings_are_both_verified(self):
        result, asked = self.run_workflow(
            drift_1=self.reviewed(finding("P1", 21, "one")), sweeps=self.reviewed(finding("P2", 24, "two")),
            **{"verify-a.rs-21": {"verdict": "refuted", "citations": "x"}})
        self.assertIn("verify-a.rs-24", asked)
        self.assertEqual((result["verdict"], [f["claim"] for f in result["findings"]]), ("Ship after fixes", ["two"]))

    def test_duplicates_merge_into_the_most_severe(self):
        result, _ = self.run_workflow(
            drift_1=self.reviewed(finding("P2", 21)), sweeps=self.reviewed(finding("P1", 24)), duplicates={"duplicates": [[0, 1, 9]]})
        self.assertEqual([(f["severity"], f["alsoFrom"]) for f in result["findings"]], [("P1", ["drift-1"])])

    def test_failed_duplicate_check_keeps_everything(self):
        result, _ = self.run_workflow(drift_1=self.reviewed(finding("P2", 21), finding("P2", 22)), duplicates=None)
        self.assertEqual((len(result["findings"]), result["failedReviewers"]), (2, []))


if __name__ == "__main__":
    unittest.main()
