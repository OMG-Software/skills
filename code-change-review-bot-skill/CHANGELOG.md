# Changelog

## Unreleased

- Shared from code-change-review: `review-angles.md` checks separators inside values, degraded results treated as complete, saved conclusions whose inputs changed, and tool flags the oldest supported version lacks.
- Shared from code-change-review: `axes/web.md` accepts a required custom request header as a CSRF defence for a script-only API.
- New skill: code-change-review for automated pull request reviewers. It shares `review-angles.md`, `axes/` and `languages/` with code-change-review (copied by `scripts/sync_shared.py`, checked in CI) and has its own `SKILL.md`, `verification.md` and `reporting.md`, without the steps a host does itself or a bot can't run.
- On a re-review, report a finding the host lists as already raised when the changes since then bring its defect back.
- `scripts/sync_shared.py` removes the copy of `review-angles.md` if code-change-review removes it, instead of failing.
