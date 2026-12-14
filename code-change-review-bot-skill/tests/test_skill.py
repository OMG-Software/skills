"""Checks that the bot skill is complete and its shared references are current."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "code-change-review-bot"
sys.path.insert(0, str(ROOT / "scripts"))
import sync_shared  # noqa: E402


class SharedReferencesTests(unittest.TestCase):
    def test_copies_match_code_change_review(self):
        self.assertEqual(sync_shared.differences(), [],
                         "run python scripts/sync_shared.py to update the shared references")

    def test_bot_files_are_not_shared(self):
        # These are written for the bot; syncing must never overwrite them.
        shared = sync_shared.shared_sources()
        for own in ("verification.md", "reporting.md"):
            self.assertNotIn(own, shared)
            self.assertTrue((SKILL / "references" / own).is_file(), own)


class SkillFileTests(unittest.TestCase):
    def setUp(self):
        self.text = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_frontmatter_names_the_folder(self):
        match = re.match(r"---\nname: (\S+)\ndescription: (.+?)\n---\n", self.text, re.S)
        self.assertIsNotNone(match, "SKILL.md must start with name and description frontmatter")
        self.assertEqual(match.group(1), SKILL.name)
        self.assertLessEqual(len(match.group(2)), 1024)

    def test_named_references_exist(self):
        for path in re.findall(r"`(references/[\w./*-]+)`", self.text):
            matches = list(SKILL.glob(path))
            self.assertTrue(matches, f"SKILL.md names {path}, which matches no file")

    def test_references_only_name_files_the_skill_has(self):
        # The shared files point at SKILL.md steps and sibling references; the
        # bot skill must have every reference file they name.
        names = set()
        for ref in SKILL.rglob("*.md"):
            names.update(re.findall(r"`(?:references/)?([\w-]+\.md)`", ref.read_text(encoding="utf-8")))
        have = {p.name for p in SKILL.rglob("*.md")}
        # Names of files in the repository under review, not in this skill.
        repository_files = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "CONTRIBUTING.md", "README.md",
                            "copilot-instructions.md", "SECURITY.md", "CHANGELOG.md"}
        self.assertEqual(sorted(names - have - repository_files), [])


if __name__ == "__main__":
    unittest.main()
