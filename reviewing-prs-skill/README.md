# reviewing-prs-skill

Reviews someone else's pull request and ends in Approve, Request changes or Comment. It pins the head commit, gatekeeps, walks a fixed table of risk axes with a concrete failure scenario for each, tries to disprove every P1 and P2 with a fresh agent, and reports in a fixed format.

Written by Martin Ball and imported from [benandez/claude-skills](https://github.com/benandez/claude-skills). Several axes and examples come from its use on a Rust desktop app, but the method applies to any repository.

[review-agent](../review-agent-skill/), [reviewing-releases](../reviewing-releases-skill/) and [merging-approved-prs](../merging-approved-prs-skill/) use this skill's axes, severity rule or model routing, so install it with any of them.

## Install

Copy `skill/reviewing-prs/` to `~/.claude/skills/reviewing-prs/`. It needs the `gh` CLI, signed in, and Git.

## Layout

```
skill/reviewing-prs/
└── SKILL.md     # the whole skill: safety, process, axes, severity, output contract
tests/           # checks the frontmatter and the sections other skills rely on
```

Only `skill/reviewing-prs/` is installed; everything else is for maintainers.

## Validation

Run from this folder:

```bash
python -m unittest discover -s tests -v
```
