# Changelog

## Unreleased

Gaps found by comparing reviews of UCSLabs/keystone#902 (sessions and step-up). That PR had been reviewed with Claude Code's built-in `code-review`, not this skill. A second reviewer then found three P2s and a dozen P3s that neither review path checked for.

- Description: "review PR 123 and post comments inline" and "re-review the PR" now name this skill, so a request to post inline comments no longer goes to the built-in `code-review`.
- `SKILL.md` step 1: open the issue a PR closes and every requirement or ADR it cites, and check each clause. The PR description's claims are checked like doc claims.
- `SKILL.md` step 1: on a large change with subagents, split full reading between reviewer agents instead of skimming. Every file that enforces a rule, every migration and their tests are read in full. Deep mode adds one independent reviewer over the whole change.
- `SKILL.md` step 1: new "Reviewing again after fixes". Re-run each earlier finding as a class against the fix, check your own suggested fix, apply earlier findings to the code the fixes add, and read the doc and description edits.
- `SKILL.md` step 4: the lifecycle walk asks what in flight will mint a new instance, what happens when a parent's state goes back, and whether an approval names its action before approval.
- `references/axes/access.md`: new axis for sign-in, sessions, tokens, permissions, grants and approvals. It is selected by `review_axes.py`, and three eval cases come from #902's misses.
- `references/review-angles.md`: added "who writes what a guard compares", revocation of in-flight work and of re-enabled parents, approval binding, data-layer functions that act by ID alone, expected races reported as `Internal`, implicit locks in lock ordering, sibling queries' `WHERE` clauses, tests that reach each guard and assert the exact error, and claims outside docs (PR body, invariant comments, closed issues).
- `references/languages/sql.md`: implicit locks from foreign keys and triggers, "same transaction" checked by `xmin` rather than by time, triggers that compare values the constrained role writes, and function volatility.
- `references/axes/data-migrations.md`: walk a rollback note against everything the up step creates, in dependency order, including widened `CHECK`s.
- `references/verification.md`: new step 5, "Check the fix you suggest".
- `evaluations/cases.json` (version 5): three cases on the access axis.
- Review dimensions: `references/review-angles.md` maps 13 dimensions to its tiers (necessity, correctness, architecture, design, security, performance, reliability, maintainability, verification, compatibility, operability, scope, evolution). `SKILL.md` step 4 says to cover each in every review and to name in the coverage note the ones a change gave nothing to check. `tests/test_review_angles.py` keeps the map pointing at sections that exist.
- New checks for the dimensions that were missing or thin:
  - necessity and scope (is it needed, cause or symptom, proportion, when size is a finding);
  - architecture (boundaries, coupling, separation of concerns);
  - long-term consequences (direction, precedent, obligations, trade-offs);
  - maintainability (future change, technical debt, what could be removed);
  - least privilege, failing safe and failure isolation, scale and contention;
  - diagnosis and operational burden;
  - tests of behaviour rather than internals, and evidence for what the PR claims.
- Tier 3 is now "Is it the right change, made the right way?". "Altitude" became "Architecture and altitude", and "Readability" became "Readability and maintainability".
- The description lists the dimensions in place of the narrower list.
- Reviewing again after fixes now runs steps 2–5, so the axis detector and the project-rules check run over the whole change, not only the new commits. Before, it pointed at steps 3–5 and a re-review could skip both.
- `references/project-rules.md`: a review now finds every rule the change must follow and checks it against each one. That covers coding and testing standards, API and naming guidelines, security baselines, decision records, glossaries, organisation-wide rules and the nuances in a directory's own `AGENTS.md`.
  - Rules are found by searching the docs, not only by following links, and picked by the area the change touches, not only by what the PR cites.
  - Each rule is checked at the stricter of its bars, and status claims ("met", "closes") are checked against the project's own definition.
  - Rules about the PR itself, and the evidence the project keeps, are checked too.
- Verification: a decision refutes a finding only when it names the case and accepts its cost. "By design" or "left to another component" refutes nothing unless a document gives that component the job and it does it. A `[P1]`/`[P2]` refuted only on a decision becomes a question to the author instead of being dropped.
- Checklist: when a change adds a member to a set (event type, error, role, state), every list of that set in the repository must include it. Expected races are now traced pair by pair to how their failure surfaces.
- Evaluation corpus version 7: three cases for project rules (an unlinked API standard, a directory's own rule, and a baseline row claimed met without evidence).
- Five new review axes, each selected by `review_axes.py` and linked from the evaluation-axis map:
  - `files-and-processes.md`: path containment, shared directories, archive extraction, uploads, permissions, atomic writes and subprocesses;
  - `outbound-requests.md`: server-side request forgery, timeouts, retries, response limits, credentials across redirects, outbound webhooks and dependency failure;
  - `parsing.md`: unsafe deserialization, XML, size and depth limits, regex backtracking, numbers, text, parser differentials and hand-written decoders;
  - `tenancy.md`: query scoping, enforcement below the application, background work, shared stores, fairness, tenant lifecycle and support tools;
  - `config-and-flags.md`: validation, safe defaults, secrets, precedence, reloading, feature flags, experiments and deploy order.

  These five have detector tests but no eval cases yet.
- `references/axes/cryptography.md`: new axis carrying a post-quantum policy:
  - classical-only public-key cryptography is not accepted;
  - the expected choices are ML-KEM-1024, ML-DSA-87 (or 256-bit SLH-DSA, LMS or XMSS), AES-256 or ChaCha20-Poly1305, SHA-384 and above, and Argon2id;
  - anything weaker needs a written justification: the spec or counterpart allows nothing stronger, or a measured performance cost;
  - draft algorithms (FN-DSA, HQC) aren't accepted until they are final;
  - it adds checks for KEMs, signatures, AEAD nonces, keys, downgrade, TLS, sizes, inventory and tests.

  `review_axes.py` selects it, `review-angles.md`'s crypto bullet states the policy, and two eval cases cover it (corpus version 6).
- Evaluation axes: the dimension map in `review-angles.md` now covers 30 evaluation axes, from necessity to reversibility. New sections cover completeness, resource lifecycle, data integrity, dependency management, compliance, portability, observability (split from operability), reversibility and testability.
- `review-angles.md`, "How far to investigate": every axis is examined along four dimensions (depth, breadth, time, conditions), as far as the change's risk calls for, and the coverage note says where the review stopped short.
- `reporting.md`, "Classifying a finding": every finding states severity, likelihood, confidence, blast radius, actionability and attribution (introduced, worsened, exposed or pre-existing). Pre-existing findings get their own report section and never affect the verdict. The `(pre-existing)` marker now means only that, and `(worsened)` and `(exposed)` mark the other two cases. `tests/test_review_angles.py` checks all 30 axes map to real sections or files, and that the four dimensions are defined.
- `references/review-angles.md`: four checks for defects reviews were missing: values that contain their format's separator (a newline in a path sent over a line-based protocol, a bare `\r`), results from a fallback or partial call treated as complete, saved conclusions not rechecked when what they were worked out from changes, and tool flags the oldest supported version lacks (tests included).

- `axes/web.md`: a required custom request header counts as a CSRF defence for a script-only API, as long as requests without it are rejected and CORS never allows an untrusted origin to send it.
- `languages/c-cpp.md`: `i = i++` is undefined only before C++17; `i++ + i++` stays the example for every version.
- `languages/shell.md`: the safe replacement for `for f in $(find …)` no longer suggests a newline-delimited `read` loop, which splits names that contain a newline.
- `languages/instructions.md`: run a project's consistency check only where you can run commands, and say so when you don't.
- `references/review-angles.md`, `references/axes/` and `references/languages/` are now shared with the new code-change-review-bot skill. After editing them, copy them there with `python ../code-change-review-bot-skill/scripts/sync_shared.py`.
- Moved into the skills monorepo. The skill now lives in `skill/code-change-review/` and the evaluation corpus in `evaluations/` (was `skills/code-change-review/` and `evals/`). The scorer and the tests read the new paths.
- CI: `.github/workflows/code-change-review-tests.yml` at the monorepo root runs the routing consistency check and the unit tests on Python 3.10 and 3.13 when this skill changes.
