"""Checks that the merging-approved-prs package is complete."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "merging-approved-prs"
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


if __name__ == "__main__":
    unittest.main()
