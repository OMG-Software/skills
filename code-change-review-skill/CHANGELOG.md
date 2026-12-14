# Changelog

## Unreleased

- Moved into the skills monorepo. The skill now lives in `skill/code-change-review/` and the evaluation corpus in `evaluations/` (was `skills/code-change-review/` and `evals/`). The scorer and the tests read the new paths.
- CI: `.github/workflows/code-change-review-tests.yml` at the monorepo root runs the routing consistency check and the unit tests on Python 3.10 and 3.13 when this skill changes.
