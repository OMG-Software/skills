# review-agent-skill

A local review, before pushing, of branches written by implementation subagents. Each branch gets a reviewer that hasn't seen the implementer's report, proof that the regression test fails without the fix, a root cause read from the code, and the [reviewing-prs](../reviewing-prs-skill/) axes and severity rule. The verdict is Ready to push, Send back or Escalate.

Written by Martin Ball and imported from [benandez/claude-skills](https://github.com/benandez/claude-skills).

## Install

Copy both of these; review-agent reads its axes and severity rule from reviewing-prs:

- `skill/review-agent/` to `~/.claude/skills/review-agent/`
- `../reviewing-prs-skill/skill/reviewing-prs/` to `~/.claude/skills/reviewing-prs/`

It needs the `gh` CLI, signed in, and Git.

## Layout

```
skill/review-agent/
└── SKILL.md     # the whole skill: process, verdicts, output contract
tests/           # checks the frontmatter and what it uses from reviewing-prs
```

Only `skill/review-agent/` is installed; everything else is for maintainers.

## Validation

Run from this folder:

```bash
python -m unittest discover -s tests -v
```
