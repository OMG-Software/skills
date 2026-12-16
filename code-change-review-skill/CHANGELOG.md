# Changelog

## Unreleased

- `references/review-angles.md`: four checks for defects reviews were missing: values that contain their format's separator (a newline in a path sent over a line-based protocol, a bare `\r`), results from a fallback or partial call treated as complete, saved conclusions not rechecked when what they were worked out from changes, and tool flags the oldest supported version lacks (tests included).
- `axes/web.md`: a required custom request header counts as a CSRF defence for a script-only API, as long as requests without it are rejected and CORS never allows an untrusted origin to send it.
- `languages/c-cpp.md`: `i = i++` is undefined only before C++17; `i++ + i++` stays the example for every version.
- `languages/shell.md`: the safe replacement for `for f in $(find …)` no longer suggests a newline-delimited `read` loop, which splits names that contain a newline.
- `languages/instructions.md`: run a project's consistency check only where you can run commands, and say so when you don't.
- `references/review-angles.md`, `references/axes/` and `references/languages/` are now shared with the new code-change-review-bot skill. After editing them, copy them there with `python ../code-change-review-bot-skill/scripts/sync_shared.py`.
- Moved into the skills monorepo. The skill now lives in `skill/code-change-review/` and the evaluation corpus in `evaluations/` (was `skills/code-change-review/` and `evals/`). The scorer and the tests read the new paths.
- CI: `.github/workflows/code-change-review-tests.yml` at the monorepo root runs the routing consistency check and the unit tests on Python 3.10 and 3.13 when this skill changes.
