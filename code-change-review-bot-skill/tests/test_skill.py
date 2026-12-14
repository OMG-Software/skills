"""Checks that the bot skill is complete and its shared references are current."""
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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


class SyncTests(unittest.TestCase):
    """sync() and differences() on a scratch source and target."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "source"
        self.target = Path(tmp.name) / "target"
        for rel in ("review-angles.md", "languages/go.md", "axes/web.md"):
            (self.source / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.source / rel).write_text(rel)
        for name, value in (("SOURCE", self.source), ("TARGET", self.target)):
            patcher = mock.patch.object(sync_shared, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_sync_copies_then_check_passes(self):
        self.assertEqual(sync_shared.sync(), 3)
        self.assertEqual(sync_shared.differences(), [])
        self.assertEqual(sync_shared.sync(), 0)

    def test_removed_sources_are_removed_here(self):
        sync_shared.sync()
        (self.source / "review-angles.md").unlink()
        (self.source / "axes" / "web.md").unlink()
        self.assertEqual(sorted(sync_shared.differences()), [
            "no longer shared: references/axes/web.md",
            "no longer shared: references/review-angles.md",
        ])
        self.assertEqual(sync_shared.sync(), 2)
        self.assertFalse((self.target / "review-angles.md").exists())
        self.assertFalse((self.target / "axes" / "web.md").exists())
        self.assertEqual(sync_shared.differences(), [])

    def test_edited_copy_is_reported_and_restored(self):
        sync_shared.sync()
        (self.target / "languages" / "go.md").write_text("edited here")
        self.assertEqual(sync_shared.differences(), ["differs: references/languages/go.md"])
        self.assertEqual(sync_shared.sync(), 1)
        self.assertEqual((self.target / "languages" / "go.md").read_text(), "languages/go.md")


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
        # The shared files point at SKILL.md and at other references, by a
        # path from the skill's root (`references/axes/web.md`) or from
        # references/ (`review-angles.md`, `axes/web.md`). Each must be a
        # file this skill has, at that path.
        # Files of the repository under review, which the guidance names.
        repository_files = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "CONTRIBUTING.md", "README.md",
                            "copilot-instructions.md", "SECURITY.md", "CHANGELOG.md"}
        missing = []
        for ref in SKILL.rglob("*.md"):
            for path in re.findall(r"`([\w./-]+\.md)`", ref.read_text(encoding="utf-8")):
                if path in repository_files:
                    continue
                if not ((SKILL / path).is_file() or (SKILL / "references" / path).is_file()):
                    missing.append(f"{ref.relative_to(SKILL).as_posix()}: {path}")
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
