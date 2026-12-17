# Changelog

## Unreleased

- From a review whose second pass, by another reviewer, found four defects in new CI gate code:
  - `review-angles.md`: new "New checks and gates" (a check that can pass without checking; a wrapper around another tool's syntax must match its parser), matching by a shortened name, and skip lists as copies of one rule.
  - `project-rules.md`: check every instance of what a rule governs, not only the first. `verification.md`: precedent refutes nothing.
  - `SKILL.md`: check that each reference reached you whole, and name any missing or cut short in the ledger; a review without the core checklist or `verification.md` doesn't call the change safe. Step 3 checks every instance a rule governs, step 4 looks at new checks and gates, and step 6 checks the output against the host's format.
  - Where the host gives no check results or workflow definitions, the summary says the CI state couldn't be read instead of naming legs. Where the host's format has no room for a step ledger (a summary of a few sentences), the summary gets one sentence naming any step skipped or not done as written.
- Shared from code-change-review, from defects another reviewer found on a PR after this bot approved it:
  - `review-angles.md`: a failed read is not an empty one; the code is checked against the PR's own ADR; an outcome after the commit point is not an ordinary failure; checks above a retry; readers need the writer's lock; copies of one rule (client checks, mocks, ports) must agree; approved text is shown with hidden characters visible; new values in shared persistent files break rollback; concurrency tests observe contention.
  - `axes/ui.md`: responses that land after newer input, refreshes during a busy view, and editing an item changed elsewhere. `axes/cross-platform.md`: Windows sharing violations and replacing open files. `axes/time.md`: timestamps compared as text.
- From a review of a dependency-upgrade PR that missed a Windows-only build break and an agent command still producing the old save variant, and never read two defects other reviewers had reported:
  - Other reviewers' feedback, where the host supplies it, is a list of leads: each reported defect is verified, and one still present with no answer is a finding that cites its report.
  - A CI leg that was skipped, cancelled or never started is unverified code: what only it builds is checked by reading, and the leg is named in the summary. `reporting.md`: a required build that cannot compile is at least `[P1]`. `verification.md`: such a finding is Confirmed by reading.
  - Step 3 compares an upgraded dependency between its old and new pins and finds every use, and searches for every remaining producer of an old form after a migration.
  - New "When the skill doesn't fit the change": the checklists are a floor, a step that can't be done as written gets the nearest check, and gaps are noted without lowering the bar. The summary carries a step ledger.
  - Shared from code-change-review: `axes/dependencies.md` "Upgrades", `axes/cross-platform.md` "Platform-gated code and skipped CI legs", consumer-side upgrade checks in `languages/rust.md` and seven other language files, and the old-form search and skipped legs in `review-angles.md`.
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
