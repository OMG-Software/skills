# skills
A collection of skills we use every day to improve our software.

| Skill | What it does | Install this folder | CI |
|---|---|---|---|
| [adversarial-code-audit](adversarial-code-audit-skill/) | White-box security audits of source code with independently verified findings | `adversarial-code-audit-skill/skill/adversarial-code-audit/` | [workflow](.github/workflows/adversarial-code-audit-tests.yml) |
| [bug-hunter](bug-hunter-skill/) | Whole-codebase defect hunting across correctness, reliability, security and more | `bug-hunter-skill/skill/bug-hunter/` | [workflow](.github/workflows/bug-hunter-tests.yml) |
| [code-change-review](code-change-review-skill/) | Reviews diffs, branches, commits and PRs, loading only the checks the change needs | `code-change-review-skill/skill/code-change-review/` | [workflow](.github/workflows/code-change-review-tests.yml) |
| [code-change-review-bot](code-change-review-bot-skill/) | code-change-review for review bots and CI jobs that post findings without a person reading them first | `code-change-review-bot-skill/skill/code-change-review-bot/` | [workflow](.github/workflows/code-change-review-bot-tests.yml) |

Each skill lives in its own `<name>-skill/` folder. Only `skill/<name>/` inside it is installed (for example into `~/.claude/skills/<name>/`); everything else (tests, evaluations, maintainer scripts and the changelog) is for maintainers. Run each skill's checks from its own folder, as its README describes. CI runs a skill's checks only when files in its folder or its workflow change.

## License

[MIT](LICENSE)
