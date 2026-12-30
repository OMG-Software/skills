"""Checks that the reviewing-prs package is complete and keeps the sections other skills use."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "reviewing-prs"
TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")


class PackageTests(unittest.TestCase):
    def test_frontmatter_names_the_folder(self):
        match = re.match(r"---\nname: (\S+)\ndescription: (.+?)\n(?:[\w-]+: .+\n)*---\n", TEXT)
        self.assertIsNotNone(match, "SKILL.md must start with name and description frontmatter")
        self.assertEqual(match.group(1), SKILL.name)
        self.assertLessEqual(len(match.group(2)), 1024)

    def test_sections_other_skills_use(self):
        # review-agent and reviewing-releases read these by name.
        for heading in ("## Axes", "## Severity rule", "## Model routing", "## Red flags"):
            self.assertRegex(TEXT, rf"(?m)^{re.escape(heading)}")

    def test_steps_other_skills_use(self):
        # reviewing-releases cites step 7 (risky areas) and step 8 (disproving findings).
        self.assertRegex(TEXT, r"(?m)^7\. \*\*Second reviewer for risky PRs")
        self.assertRegex(TEXT, r"(?m)^8\. \*\*Try to disprove each P1/P2")


if __name__ == "__main__":
    unittest.main()
