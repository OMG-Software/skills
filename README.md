# skills
A collection of skills we use every day to improve our software.

| Skill | What it does | Install this folder | CI |
|---|---|---|---|
| [adversarial-code-audit](adversarial-code-audit-skill/) | White-box security audits of source code with independently verified findings | `adversarial-code-audit-skill/skill/adversarial-code-audit/` | [workflow](.github/workflows/adversarial-code-audit-tests.yml) |
| [bug-hunter](bug-hunter-skill/) | Whole-codebase defect hunting across correctness, reliability, security and more | `bug-hunter-skill/skill/bug-hunter/` | [workflow](.github/workflows/bug-hunter-tests.yml) |
| [code-change-review](code-change-review-skill/) | Reviews diffs, branches, commits and PRs, loading only the checks the change needs | `code-change-review-skill/skill/code-change-review/` | [workflow](.github/workflows/code-change-review-tests.yml) |
| [code-change-review-bot](code-change-review-bot-skill/) | code-change-review for review bots and CI jobs that post findings without a person reading them first | `code-change-review-bot-skill/skill/code-change-review-bot/` | [workflow](.github/workflows/code-change-review-bot-tests.yml) |
| [merging-approved-prs](merging-approved-prs-skill/) | Merge sweep for `storytold/wordcraft`: finds approved PRs that are safe to land, and merges only the ones a person picks. Uses reviewing-prs and review-agent | `merging-approved-prs-skill/skill/merging-approved-prs/` | [workflow](.github/workflows/merging-approved-prs-tests.yml) |
| [review-agent](review-agent-skill/) | Pre-push review of branches written by implementation subagents, ending in Ready to push, Send back or Escalate. Needs reviewing-prs | `review-agent-skill/skill/review-agent/` | [workflow](.github/workflows/review-agent-tests.yml) |
| [reviewing-prs](reviewing-prs-skill/) | Reviews someone else's PR along fixed risk axes, ending in Approve, Request changes or Comment | `reviewing-prs-skill/skill/reviewing-prs/` | [workflow](.github/workflows/reviewing-prs-tests.yml) |
| [reviewing-releases](reviewing-releases-skill/) | Reviews everything on `main` since the last release tag, ending in Ship, Ship after fixes or Hold (or Incomplete). Needs reviewing-prs | `reviewing-releases-skill/skill/reviewing-releases/` | [workflow](.github/workflows/reviewing-releases-tests.yml) |

Each skill lives in its own `<name>-skill/` folder. Only `skill/<name>/` inside it is installed (for example into `~/.claude/skills/<name>/`); everything else (tests, evaluations, maintainer scripts and the changelog) is for maintainers. Run each skill's checks from its own folder, as its README describes. CI runs a skill's checks only when its folder, its workflow or another skill's files it depends on change.

merging-approved-prs, review-agent, reviewing-prs and reviewing-releases were written by Martin Ball and come from [benandez/claude-skills](https://github.com/benandez/claude-skills). They are included here under the MIT license with his agreement.

## License

[MIT](LICENSE)
