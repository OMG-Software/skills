#!/usr/bin/env python3
"""Copy the references this skill shares with code-change-review.

The bot skill writes its own SKILL.md, verification.md and reporting.md, and
takes the review checklist, the language files and the axis files from
code-change-review unchanged, so a fix to either reaches both. Run it from
anywhere after changing a shared file in code-change-review:

    python scripts/sync_shared.py          # copy the shared files
    python scripts/sync_shared.py --check  # exit 1 if any copy differs

A shared file removed from code-change-review is removed here too.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "code-change-review-skill" / "skill" / "code-change-review" / "references"
TARGET = ROOT / "skill" / "code-change-review-bot" / "references"

# Files and folders under references/ that are copied as they are.
SHARED_FILES = ("review-angles.md", "project-rules.md")
SHARED_DIRS = ("languages", "axes")


def shared_sources() -> dict[str, Path]:
    """Map each shared file that exists in code-change-review, by its path
    under references/, to its source."""
    found: dict[str, Path] = {}
    for name in SHARED_FILES:
        if (SOURCE / name).is_file():
            found[name] = SOURCE / name
    for folder in SHARED_DIRS:
        for path in sorted((SOURCE / folder).glob("*.md")):
            found[f"{folder}/{path.name}"] = path
    return found


def stale_targets(sources: dict[str, Path]) -> list[Path]:
    """Copies of shared files whose source no longer exists."""
    stale = [TARGET / name for name in SHARED_FILES if name not in sources and (TARGET / name).is_file()]
    for folder in SHARED_DIRS:
        for path in sorted((TARGET / folder).glob("*.md")):
            if f"{folder}/{path.name}" not in sources:
                stale.append(path)
    return stale


def differences() -> list[str]:
    """Describe each way the copies differ from code-change-review."""
    sources = shared_sources()
    problems = []
    for rel, src in sources.items():
        dst = TARGET / rel
        if not dst.is_file():
            problems.append(f"not copied: references/{rel}")
        elif dst.read_bytes() != src.read_bytes():
            problems.append(f"differs: references/{rel}")
    for path in stale_targets(sources):
        problems.append(f"no longer shared: references/{path.relative_to(TARGET).as_posix()}")
    return problems


def sync() -> int:
    """Copy every shared file and remove stale copies; return how many changed."""
    sources = shared_sources()
    changed = 0
    for rel, src in sources.items():
        dst = TARGET / rel
        data = src.read_bytes()
        if dst.is_file() and dst.read_bytes() == data:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        changed += 1
    for path in stale_targets(sources):
        path.unlink()
        changed += 1
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report differences instead of copying")
    args = parser.parse_args(argv)
    if not SOURCE.is_dir():
        print(f"code-change-review not found at {SOURCE}", file=sys.stderr)
        return 2
    if args.check:
        problems = differences()
        for line in problems:
            print(line)
        if problems:
            print("Run python scripts/sync_shared.py to update the copies.", file=sys.stderr)
            return 1
        print("Shared references match code-change-review.")
        return 0
    print(f"Updated {sync()} shared file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
