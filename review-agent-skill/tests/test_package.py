"""Checks that the review-agent package is complete and that what it uses from reviewing-prs exists."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "review-agent"
TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")
REVIEWING_PRS = ROOT.parent / "reviewing-prs-skill" / "skill" / "reviewing-prs" / "SKILL.md"


class PackageTests(unittest.TestCase):
    def test_frontmatter_names_the_folder(self):
        match = re.match(r"---\nname: (\S+)\ndescription: (.+?)\n(?:[\w-]+: .+\n)*---\n", TEXT)
        self.assertIsNotNone(match, "SKILL.md must start with name and description frontmatter")
        self.assertEqual(match.group(1), SKILL.name)
        self.assertLessEqual(len(match.group(2)), 1024)

    def test_reviewing_prs_has_what_this_skill_uses(self):
        text = REVIEWING_PRS.read_text(encoding="utf-8")
        for heading in ("## Axes", "## Severity rule"):
            self.assertRegex(text, rf"(?m)^{re.escape(heading)}")


if __name__ == "__main__":
    unittest.main()
