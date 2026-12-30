# merging-approved-prs-skill

A semi-automatic merge sweep for `storytold/wordcraft`. A read-only script finds pull requests approved on their current head (or whose code is still exactly what was approved), within size limits, with green CI and no conflicts or open threads. The agent gives each a light read, a person picks, and only the picks are squash-merged, pinned to the checked head.

Written by Martin Ball and imported from [benandez/claude-skills](https://github.com/benandez/claude-skills).

**This skill is specific to one repository and one maintainer.** `SKILL.md` names Martin as the person who picks, and it and `scan.py` hard-code wordcraft's risky paths, CI checks, documentation layout and blocked authors. `scan.py --repo` changes which repository is scanned, not those rules; adapt both files before using it elsewhere.

## Install

Copy `skill/merging-approved-prs/` to `~/.claude/skills/merging-approved-prs/`. It hands doubtful pull requests to [reviewing-prs](../reviewing-prs-skill/) and checks rebased branches with [review-agent](../review-agent-skill/), so install those too.

It needs Python 3.10+, Git 2.40+ (for `git merge-tree --merge-base`), the `gh` CLI, signed in, and a local clone of the repository.

## Layout

```
skill/merging-approved-prs/
├── SKILL.md           # the process: scan, light read, report, pick, land
└── scripts/scan.py    # finds candidates; never merges, comments or pushes
tests/                 # checks the package and scan.py's approval, CI, conflict and exclusion rules
```

Only `skill/merging-approved-prs/` is installed; everything else is for maintainers.

## Validation

Run from this folder:

```bash
python -m unittest discover -s tests -v
```
