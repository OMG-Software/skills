# Changelog

## Unreleased

- Shared from code-change-review: the new `axes/access.md`, plus new checks in `review-angles.md`, `languages/sql.md` and `axes/data-migrations.md` (who writes what a guard compares, revocation of in-flight work, approval binding, tests that reach each guard, implicit locks, rollback notes).
- On a re-review, check that each raised finding's fix closes its class and not just the example, and apply raised findings to the code the new commits add.
- The PR description, the issue it closes and the requirements it cites are checked as claims.
- The lifecycle walk asks what in flight will mint a new instance, what happens when a parent's state goes back, and whether an approval names its action first.
- `references/verification.md`: new step 5, "Check the fix you suggest".
- Shared from code-change-review: the review-dimension map and the new checks for necessity, architecture, long-term consequences, maintainability, least privilege, failure isolation, scale, operational burden and evidence. The description and step 4's tiers list the same dimensions.
- Step 3 finds every rule the change must follow, not only the linked ones, using the shared `project-rules.md`.
- `verification.md`: a decision refutes a finding only when it names the case and accepts its cost.
- Shared from code-change-review: five new review axes (`files-and-processes`, `outbound-requests`, `parsing`, `tenancy`, `config-and-flags`).
- Shared from code-change-review:
  - the cryptography axis and its post-quantum policy;
  - the map of 30 evaluation axes, with new sections for completeness, resource lifecycle, data integrity, dependency management, compliance, portability, observability, reversibility and testability;
  - "How far to investigate" (depth, breadth, time, conditions).
- `references/reporting.md`: every finding is classified by severity, likelihood, confidence, blast radius, actionability and attribution. A `pre-existing` finding never blocks the merge.
- Shared from code-change-review: `review-angles.md` checks separators inside values, degraded results treated as complete, saved conclusions whose inputs changed, and tool flags the oldest supported version lacks.

- Shared from code-change-review: `axes/web.md` accepts a required custom request header as a CSRF defence for a script-only API.
- New skill: code-change-review for automated pull request reviewers. It shares `review-angles.md`, `axes/` and `languages/` with code-change-review (copied by `scripts/sync_shared.py`, checked in CI) and has its own `SKILL.md`, `verification.md` and `reporting.md`, without the steps a host does itself or a bot can't run.
- On a re-review, report a finding the host lists as already raised when the changes since then bring its defect back.
- `scripts/sync_shared.py` removes the copy of `review-angles.md` if code-change-review removes it, instead of failing.
