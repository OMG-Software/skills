import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill/bug-hunter"


class PackageTests(unittest.TestCase):
    def test_local_markdown_links(self):
        missing = []
        for f in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", f.read_text(encoding="utf-8")):
                if "://" in link or link.startswith("#"):
                    continue
                if not (f.parent / link.split("#")[0]).is_file():
                    missing.append(f"{f.relative_to(SKILL)}: {link}")
        self.assertFalse(missing, "Missing local references:\n" + "\n".join(sorted(set(missing))))

    def test_required_assets_and_helpers(self):
        required = (
            "SKILL.md", "scripts/inventory.py", "scripts/check_coverage.py",
            "scripts/run_state.py", "assets/plan-template.md", "assets/finding-template.json",
        )
        missing = [p for p in required if not (SKILL / p).is_file()]
        self.assertFalse(missing, f"Missing installed package files: {missing}")

    def test_skill_name_matches_directory(self):
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = content.split("---", 2)[1]
        self.assertIn(f"name: {SKILL.name}\n", frontmatter)

    def test_evaluation_ids_unique_and_have_controls(self):
        cases = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases), 24)
        self.assertEqual(len(cases), len({x["id"] for x in cases}))
        self.assertTrue(any(not c["expected"] for c in cases), "Missing clean controls")
        for c in cases:
            self.assertTrue(c["files"] and c["negative_controls"], c["id"])
            self.assertIsInstance(c["expected"], list)
            for path, content in c["files"].items():
                p = PurePosixPath(path)
                self.assertFalse(p.is_absolute() or ".." in p.parts or "\\" in path, path)
                self.assertIsInstance(content, str)

    def test_cli_init_check_export(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            target = root / "target"
            target.mkdir()
            (target / "app.py").write_text("pass\n")
            inv, run = root / "inventory.json", root / "run"

            def call(script, *args):
                return subprocess.run([sys.executable, str(SKILL/"scripts"/script), *map(str,args)],
                                      capture_output=True, text=True, timeout=30)
            r = call("inventory.py", "--root", target, "--output", inv)
            self.assertEqual(r.returncode, 0, r.stderr)
            r = call("run_state.py", "init", run, inv)
            self.assertEqual(r.returncode, 0, r.stderr)
            r = call("run_state.py", "check", run)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertFalse(json.loads(r.stdout)["mechanically_closed"])
            r = call("run_state.py", "export", run)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads((run/"findings.json").read_text())["findings"], [])
            self.assertTrue((run/"findings.sarif").is_file())


if __name__ == "__main__":
    unittest.main()
