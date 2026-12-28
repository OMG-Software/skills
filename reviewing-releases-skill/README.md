# reviewing-releases-skill

A static review of everything that landed on `main` since the last release tag. It looks for what reviewing each pull request alone leaves out: code that landed after approval, pull requests that clash with each other, risk areas seen whole, the repository's hard rules, and the claims the release makes. A second agent checks every P1 and P2, and the advisory verdict is Ship, Ship after fixes or Hold, or Incomplete if a reviewer failed.

Written by Martin Ball and imported from [benandez/claude-skills](https://github.com/benandez/claude-skills).

It starts many reviewers, up to six at once and most of them on Opus. It runs only when you invoke it (`/reviewing-releases [from] [to]`).

## Install

Copy both of these; the reviewers read their axes and severity rule from [reviewing-prs](../reviewing-prs-skill/):

- `skill/reviewing-releases/` to `~/.claude/skills/reviewing-releases/`
- `../reviewing-prs-skill/skill/reviewing-prs/` to `~/.claude/skills/reviewing-prs/`

The skill and its workflow refer to each other by those paths, so a project-level `.claude/skills/` install needs the paths edited. The workflow runs from the skill's folder; it doesn't need copying to `~/.claude/workflows/`.

It needs Claude Code with workflows, Python 3.10+, Bash, Git 2.36+ (for `git show --remerge-diff`) and the `gh` CLI, signed in.

## Layout

```
skill/reviewing-releases/
├── SKILL.md                          # the steps, which the workflow's reviewers also read
├── scripts/
│   ├── inventory.sh                  # lists what landed, and any drift from what was approved
│   └── args.py                       # plans the reviewers from the inventory
└── workflows/reviewing-releases.js   # runs the reviewers, verifies findings, returns the verdict
tests/                                # checks the package, planner and inventory, and runs the workflow with fake agents
```

Only `skill/reviewing-releases/` is installed; everything else is for maintainers.

## Validation

Run from this folder (the workflow tests need Node and are skipped without it):

```bash
python -m unittest discover -s tests -v
```
