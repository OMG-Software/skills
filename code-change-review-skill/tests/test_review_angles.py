"""The core checklist covers every evaluation axis, and its map points at sections and files that exist."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

REFERENCES = Path(__file__).resolve().parents[1] / "skill" / "code-change-review" / "references"
ANGLES = REFERENCES / "review-angles.md"

EVALUATION_AXES = (
    "Necessity", "Correctness", "Completeness", "Architecture", "Abstraction", "Design", "Security", "Privacy",
    "Performance", "Scalability", "Reliability", "Resilience", "Concurrency", "Data integrity", "Compatibility",
    "Maintainability", "Complexity", "Consistency", "Testability", "Test coverage", "Observability",
    "Operability", "Portability", "Dependency management", "Resource lifecycle", "Compliance", "Scope",
    "Evolvability", "Documentation", "Reversibility",
)
DIMENSIONS = ("Depth", "Breadth", "Time", "Conditions")


def table_rows(text: str, names: tuple[str, ...]) -> dict[str, list[str]]:
    rows = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] in names:
            rows[cells[0]] = cells[1:]
    return rows


class EvaluationAxisMapTests(unittest.TestCase):
    def setUp(self):
        self.text = ANGLES.read_text(encoding="utf-8")
        self.rows = table_rows(self.text, EVALUATION_AXES)
        self.tiers = set(re.findall(r"^## (Tier \d)", self.text, re.M))
        self.sections = set(re.findall(r"^### (.+?)\s*$", self.text, re.M))

    def test_every_axis_is_mapped(self):
        self.assertEqual(set(EVALUATION_AXES), set(self.rows))

    def test_each_mapping_names_a_real_tier_section_or_axis_file(self):
        for axis, cells in self.rows.items():
            with self.subTest(axis=axis):
                # "Tier 3, Simplicity and over-engineering; Duplication and reuse; axes/privacy.md"
                for part in cells[1].split(";"):
                    part = part.strip()
                    if part.startswith("axes/"):
                        self.assertTrue((REFERENCES / part).is_file(), f"{axis}: no file {part}")
                        continue
                    tier = re.match(r"(Tier \d)(?:, (.+))?$", part)
                    if tier:
                        self.assertIn(tier.group(1), self.tiers)
                        name = tier.group(2)
                    else:
                        name = part
                    if name:
                        self.assertIn(name, self.sections, f"{axis}: no section {name!r}")

    def test_the_four_dimensions_are_defined(self):
        self.assertEqual(set(DIMENSIONS), set(table_rows(self.text, DIMENSIONS)))


if __name__ == "__main__":
    unittest.main()
