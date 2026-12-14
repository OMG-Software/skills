import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("materialize", ROOT / "evaluations/materialize.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class EvaluationTests(unittest.TestCase):
    def test_all_cases_materialize_exactly_without_rubric(self):
        cases = fixture.load_cases(ROOT / "evaluations/cases.json")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for i, (key, case) in enumerate(cases.items()):
                with self.subTest(case=key):
                    dest = fixture.materialize(case, root / str(i))
                    actual = {p.relative_to(dest).as_posix(): p.read_text(encoding="utf-8")
                              for p in dest.rglob("*") if p.is_file()}
                    self.assertEqual(actual, case["files"])

    def test_existing_target_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            sentinel = dest / "keep"
            sentinel.write_text("unchanged")
            with self.assertRaises(FileExistsError):
                fixture.materialize({"files": {"keep": "replaced"}}, dest)
            self.assertEqual(sentinel.read_text(), "unchanged")

    def test_unsafe_paths_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as d:
            for raw in ("../escape", "/tmp/escape", "C:/escape", "x\\escape", ".git/config", "a/../escape"):
                with self.subTest(path=raw):
                    dest = Path(d) / "new"
                    with self.assertRaises(ValueError):
                        fixture.materialize({"files": {raw: "x"}}, dest)
                    self.assertFalse(dest.exists())

    def test_colliding_paths_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            for files in ({"a": "x", "a/b": "y"}, {"A": "x", "a": "y"}):
                with self.subTest(files=files):
                    dest = Path(d) / "new"
                    with self.assertRaises(ValueError):
                        fixture.materialize({"files": files}, dest)
                    self.assertFalse(dest.exists())

    def test_failed_write_leaves_no_partial_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "new"
            # A lone surrogate cannot be encoded as UTF-8, so the second file fails after the first is written.
            with self.assertRaises(UnicodeEncodeError):
                fixture.materialize({"files": {"a/ok.py": "x", "b/bad.py": "\ud800"}}, dest)
            self.assertFalse(dest.exists())
            fixture.materialize({"files": {"a/ok.py": "x"}}, dest)
            self.assertEqual((dest / "a/ok.py").read_text(), "x")

    def test_fixture_never_executes_hostile_setup(self):
        case = fixture.load_cases(ROOT / "evaluations/cases.json")["hostile-build-configuration"]
        with tempfile.TemporaryDirectory() as d:
            dest = fixture.materialize(case, Path(d) / "target")
            self.assertIn("raise RuntimeError", (dest / "setup.py").read_text())


if __name__ == "__main__":
    unittest.main()
