import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skill/bug-hunter"


class StateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (SKILL / "scripts/run_state.py").is_file():
            raise RuntimeError("Missing installed skill helper: scripts/run_state.py")
        sys.path.insert(0, str(SKILL / "scripts"))
        cls.addClassCleanup(sys.path.remove, str(SKILL / "scripts"))
        import run_state
        cls.state = run_state

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "target"
        self.root.mkdir()
        self.dest = self.root.parent / "run-1"
        self.snapshot = {"kind": "git-commit", "root": str(self.root), "commit": "abc", "inventory_sha256": "test"}
        self.inventory = {"schema": 1, "snapshot": self.snapshot, "files": [{"path": "a.py", "kind": "regular"}], "errors": []}
        self.state.initialize(self.dest, self.inventory, "deep", "T0", True)
        self.data = list(self.state.load_run(self.dest))

    def complete(self):
        run, _, coverage, _, _, critiques, _ = self.data
        run.update(snapshot_checked=True, model_complete=True, history_checked=True, chain_sweep_complete=True,
                   second_hunt="Separate agent inspected high-risk paths.")
        coverage["files"][0].update(status="inspected", component="app", reason="All branches traced.")
        for c in sorted(self.state.CATEGORIES):
            coverage["obligations"].append(dict(id="app:"+c, kind="category", component="app", category=c,
                                                status="complete", owner="hunter", paths=["a.py"], evidence="Source check a.py:1."))
        for s in sorted(self.state.SWEEPS):
            coverage["obligations"].append(dict(id=s, kind="sweep", status="complete", owner="hunter",
                                                paths=["a.py"], evidence="Source check a.py:1."))
        for i in (1, 2):
            critiques.append(dict(round=i, critic="critic-"+str(i), independent=True,
                                  checks=[dict(name=k,result="checked") for k in sorted(self.state.CHECKS)], added=[], reopened=[]))

    def finding(self, status="confirmed"):
        f = json.loads((SKILL / "assets/finding-template.json").read_text())
        f.update(fingerprint="app.wrong-total", root_cause_at="a.py#total", failed_contract="sum", title="Wrong total",
                 status=status, evidence_level="E1", severity="P2" if status in self.state.ACTIVE else None,
                 source_ref=self.snapshot, location=dict(path="a.py", start_line=1, end_line=2), units=["app:COR"],
                 trigger="[1]", expected="1", actual="0", impact="Wrong result",
                 facts=[dict(claim="last omitted", status="established", evidence="a.py:2")], found_by="hunter",
                 verification=dict(by="verifier", independent=True, disprove_attempts=["Checked contract and all callers."], verdict="confirmed"),
                 static_proof="Slice excludes last input by language semantics.",
                 variants=dict(lexical="total", structural="slice checked", semantic="all totals checked", instances=[]),
                 remediation="Sum all items", regression_test="Expect 1 and empty 0", first_seen="run-1")
        self.data[-1].append((f["fingerprint"], f))
        return f

    def check(self):
        return self.state.validate(self.data)

    def reproduction(self):
        return dict(completed=True, command="test", snapshot=self.snapshot, input_hash="abc", expected="1",
                    observed="0", exit_status=1, assertions="assertion failed", environment="isolated",
                    limits="1 second", authorization="approved")

    def test_initialization_is_open_not_invalid(self):
        r = self.check()
        self.assertFalse(r["mechanically_closed"])
        self.assertEqual(r["errors"], [])

    def test_existing_run_not_overwritten(self):
        with self.assertRaises(FileExistsError):
            self.state.initialize(self.dest, self.inventory, "deep", "T0")

    def test_inside_target_rejected(self):
        with self.assertRaises(ValueError):
            self.state.initialize(self.root/"run", self.inventory, "deep", "T0")

    def test_complete_run(self):
        self.complete()
        self.assertTrue(self.check()["mechanically_closed"], self.check())

    def test_missing_category(self):
        self.complete()
        self.data[2]["obligations"].pop(0)
        self.assertFalse(self.check()["mechanically_closed"])

    def test_missing_sweep(self):
        self.complete()
        self.data[2]["obligations"].pop()
        self.assertFalse(self.check()["mechanically_closed"])

    def test_deep_requires_two_stable_rounds(self):
        self.complete()
        self.data[5].pop()
        self.assertFalse(self.check()["mechanically_closed"])

    def test_critique_reopening_invalidates_closure(self):
        self.complete()
        self.data[5][-1]["reopened"] = ["app:COR"]
        self.assertFalse(self.check()["mechanically_closed"])

    def test_valid_static_proof(self):
        self.complete()
        self.finding()
        self.assertTrue(self.check()["mechanically_closed"], self.check())

    def test_unknown_fact_blocks_confirmation(self):
        self.complete()
        self.finding()["facts"][0]["status"] = "unknown"
        self.assertTrue(self.check()["errors"])

    def test_runtime_required(self):
        self.complete()
        self.finding()["runtime_required"] = True
        self.assertTrue(self.check()["errors"])

    def test_interrupted_reproduction_rejected(self):
        self.complete()
        self.finding().update(evidence_level="E3", reproduction={"completed": False})
        self.assertTrue(self.check()["errors"])

    def test_completed_reproduction(self):
        self.complete()
        self.data[0]["tier"] = "T2"
        self.finding().update(evidence_level="E3", runtime_required=True, reproduction=self.reproduction())
        self.assertTrue(self.check()["mechanically_closed"], self.check())

    def test_read_only_reproduction_rejected(self):
        self.complete()
        self.finding().update(evidence_level="E3", reproduction=self.reproduction())
        self.assertIn("app.wrong-total: E3 requires execution capability", self.check()["errors"])

    def test_no_self_verification_as_independent(self):
        self.complete()
        self.finding()["verification"]["by"] = "hunter"
        self.assertTrue(self.check()["errors"])

    def test_stale_finding_rejected(self):
        self.complete()
        self.finding()["source_ref"] = {"commit": "old"}
        self.assertTrue(self.check()["errors"])

    def test_duplicate_root_cause_rejected(self):
        self.complete()
        f = copy.deepcopy(self.finding())
        f["fingerprint"] = "app.duplicate"
        self.data[-1].append((f["fingerprint"], f))
        self.assertTrue(self.check()["errors"])

    def test_unresolved_without_severity_partial(self):
        self.complete()
        f = self.finding("needs-validation")
        f["blocker"] = "Unknown deployment"
        f["facts"][0]["status"] = "unknown"
        f["verification"]["verdict"] = "unresolved"
        r = self.check()
        self.assertFalse(r["mechanically_closed"])
        self.assertEqual(r["errors"], [])

    def test_unresolved_with_severity_rejected(self):
        self.complete()
        self.finding("needs-validation")["severity"] = "P1"
        self.assertTrue(self.check()["errors"])

    def test_regression_lineage(self):
        self.complete()
        f = self.finding("regressed")
        self.assertTrue(self.check()["errors"])
        f.update(prior_status="fixed", prior_snapshot={"commit": "old"})
        self.assertTrue(self.check()["mechanically_closed"])

    def test_open_lead_partial(self):
        self.complete()
        self.data[3].append(dict(id="L1", unit="app:COR", location="a.py", hypothesis="Wrong result",
                                 source="search", owner="hunter", priority=2, status="open", disposition=""))
        self.assertFalse(self.check()["mechanically_closed"])

    def test_chain_unverified_component(self):
        self.complete()
        f = self.finding("needs-validation")
        f["verification"]["verdict"] = "unresolved"
        f["blocker"] = "unknown"
        self.data[4].append(dict(id="C1", outcome="Loss",
                                 steps=[dict(condition="a",effect="b",evidence="a.py:1"),dict(condition="b",effect="c",evidence="a.py:2")],
                                 components=[f["fingerprint"]], status="confirmed", blocker="", finding=""))
        self.assertTrue(self.check()["errors"])

    def test_export_and_no_overwrite(self):
        self.complete()
        self.finding()
        self.state.export(self.data, self.dest)
        r = json.loads((self.dest/"findings.sarif").read_text())
        self.assertEqual(r["runs"][0]["tool"]["driver"]["name"], "bug-hunter")
        self.assertEqual(r["runs"][0]["results"][0]["partialFingerprints"]["rootCause"], "app.wrong-total")
        with self.assertRaises(ValueError):
            self.state.export(self.data, self.dest)

    def test_partial_export_only_confirmed(self):
        self.complete()
        f = self.finding("needs-validation")
        f["verification"]["verdict"] = "unresolved"
        f["blocker"] = "unknown"
        self.state.export(self.data, self.dest)
        r = json.loads((self.dest/"findings.json").read_text())
        self.assertFalse(r["mechanically_closed"])
        self.assertEqual(r["findings"], [])

    def test_failed_export_publishes_nothing_and_can_retry(self):
        self.complete()
        self.finding()
        real = self.state.write

        def fail_on_sarif(path, value):
            if path.name == "findings.sarif":
                raise OSError("disk full")
            real(path, value)
        with patch.object(self.state, "write", fail_on_sarif):
            with self.assertRaises(OSError):
                self.state.export(self.data, self.dest)
        self.assertFalse((self.dest/"findings.json").exists())
        self.state.export(self.data, self.dest)
        self.assertTrue((self.dest/"findings.json").is_file() and (self.dest/"findings.sarif").is_file())

    def test_failed_write_leaves_no_truncated_file(self):
        target = self.dest / "partial.json"
        with patch.object(Path, "open", side_effect=lambda *a, **k: _FailingFile(target)):
            with self.assertRaises(OSError):
                self.state.write(target, {"a": 1})
        self.assertFalse(target.exists())

    def test_failed_initialize_leaves_no_partial_run(self):
        bad = copy.deepcopy(self.inventory)
        del bad["files"][0]["kind"]  # Fails after inventory.json and run.json are written.
        run = self.root.parent / "run-2"
        with self.assertRaises(KeyError):
            self.state.initialize(run, bad, "deep", "T0")
        self.assertFalse(run.exists())
        self.state.initialize(run, self.inventory, "deep", "T0")
        self.assertTrue((run / "coverage.json").is_file())

    def test_quick_never_full(self):
        self.complete()
        self.data[0]["profile"] = "quick"
        self.assertFalse(self.check()["mechanically_closed"])


class _FailingFile:
    """Creates the file, then fails mid-write like a full disk."""
    def __init__(self, path):
        with open(path, "w") as f:  # Path.open is patched by the caller.
            f.write("{")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def write(self, text):
        raise OSError("disk full")


if __name__ == "__main__":
    unittest.main()
