# Changelog

## Unreleased

- Add monorepo-aware unit and package-integrity tests, 24 blind behavioural evaluation scenarios, a fixture materializer and scoped CI.
- Align installation paths and skill metadata with the `skill/bug-hunter/` layout.
- Helpers: `inventory.py` ignores inherited `GIT_DIR`-style variables, refuses `--output` inside the target, and routes compound vendor directories (`node_modules/`, `third-party/`) and more infrastructure directories (`deploy/`, `charts/`, `manifests/`, `kubernetes/`, `kustomize/`, `.github/actions/`).
- Helpers: `run_state.py init` and `export`, and the fixture materializer, are all-or-nothing on failure so they can be retried; SARIF driver name is now `bug-hunter`.
- CI: run on `ubuntu-24.04` (Python 3.9 is unavailable on 26.04) with SHA-pinned actions; `actions/checkout` v6.0.3+ is required for this SHA-256 repository.

## 2.0.0

- Explicit whole-system behavioural model, invariant-first investigation, separate lead generation and failure composition.
- Six mandatory sweeps, iterative coverage critique, fresh-agent roles and capability tiers.
- Durable run records, stable root-cause identities, history/variant reconciliation, E0–E3 evidence gates, structured finding template, JSON and SARIF exports.
- Mechanical validation of coverage, stale findings, verification, evidence, chain dependencies, historical status and closure; no automatic claim of semantic correctness.
- Retained v1 inventory, language/domain guidance, coverage helper and existing tests; expanded tests and behavioural cases.
- Read-only target policy strengthened around executable tool configuration, isolation, secrets and scratch ownership.
