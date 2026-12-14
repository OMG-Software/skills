# code-change-review-bot-skill

A version of [code-change-review](../code-change-review-skill/) for automated pull request reviewers: a review bot or CI job whose host supplies the diff, the changed files and the output format, and posts the findings without a person reading them first. [omg-review-bot](https://github.com/OMG-Software/omg-review-bot) ships it as its built-in skill.

It reviews by the same checklist, language files and review axes as code-change-review, and leaves out what a bot either handles itself or can't do:

- fetching the change, pinning commits and reading earlier comments (the host supplies them);
- choosing which language files to read (the host sends the ones the change needs);
- report templates, display limits and posting to the PR (the host sets the format and posts);
- verification by separate agents and running tests (a bot can do neither, so it gets a self-check pass instead).

What it keeps is sent with every review, so it is about 40% smaller than code-change-review sent whole.

## Layout

```
skill/code-change-review-bot/
├── SKILL.md                  # the bot workflow (written for this skill)
└── references/
    ├── verification.md       # proving findings, false-positive patterns, the unattended bar (written for this skill)
    ├── reporting.md          # the P1-P5 severity scale and the gate rule (written for this skill)
    ├── review-angles.md      # copied from code-change-review
    ├── axes/                 # copied from code-change-review
    └── languages/            # copied from code-change-review
scripts/sync_shared.py        # copies the shared references; --check reports drift
tests/                        # checks the copies are current and every reference named exists
```

Only `skill/code-change-review-bot/` is installed; everything else is for maintainers.

## Shared references

`review-angles.md`, `axes/` and `languages/` are maintained in code-change-review. Edit them there, then copy them here:

```bash
python scripts/sync_shared.py
```

CI runs `python scripts/sync_shared.py --check` whenever this skill or code-change-review's references change, so a shared file edited in one place and not the other fails the build. `SKILL.md`, `verification.md` and `reporting.md` are this skill's own: when a change to code-change-review's versions also applies to a bot, make it here by hand.

## Validation

Run from this folder:

```bash
python scripts/sync_shared.py --check
python -m unittest discover -s tests -v
```
