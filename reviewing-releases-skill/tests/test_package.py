"""Checks that the reviewing-releases package is complete and its workflow parses."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "reviewing-releases"
TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")


class PackageTests(unittest.TestCase):
    def test_frontmatter_names_the_folder(self):
        match = re.match(r"---\nname: (\S+)\ndescription: (.+?)\n(?:[\w-]+: .+\n)*---\n", TEXT)
        self.assertIsNotNone(match, "SKILL.md must start with name and description frontmatter")
        self.assertEqual(match.group(1), SKILL.name)
        self.assertLessEqual(len(match.group(2)), 1024)

    def test_installed_paths_exist(self):
        # ~/.claude/skills/<name>/<path> is <name>-skill/skill/<name>/<path> in this repository.
        missing = []
        for f in SKILL.rglob("*"):
            if f.suffix not in {".md", ".py", ".sh", ".js"}:
                continue
            for name, path in re.findall(r"~/\.claude/skills/([\w-]+)/([\w./-]+\w)", f.read_text(encoding="utf-8")):
                if not (ROOT.parent / f"{name}-skill" / "skill" / name / path).is_file():
                    missing.append(f"{f.relative_to(SKILL).as_posix()}: {name}/{path}")
        self.assertEqual(missing, [])

    def test_inventory_is_executable(self):
        # SKILL.md runs it directly, not through bash.
        self.assertTrue(os.access(SKILL / "scripts" / "inventory.sh", os.X_OK))

    def test_workflow_steps_match_the_skill(self):
        # The workflow sends each reviewer to "### <step>. <title>" in SKILL.md.
        script = (SKILL / "workflows" / "reviewing-releases.js").read_text(encoding="utf-8")
        steps = re.search(r"const STEP = \{(.+?)\}", script).group(1)
        pairs = re.findall(r"(\d+): '(\w+)'", steps)
        self.assertEqual([n for n, _ in pairs], ["3", "4", "5", "6", "7"])
        for number, title in pairs:
            self.assertRegex(TEXT, rf"(?m)^### {number}\. {title}$")

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_workflow_parses(self):
        # The workflow runtime runs the body as an async function, so check it as one.
        script = (SKILL / "workflows" / "reviewing-releases.js").read_text(encoding="utf-8")
        body = "async function workflow() {\n" + script.replace("export const meta", "const meta", 1) + "\n}\n"
        r = subprocess.run(["node", "--check", "-"], input=body, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
