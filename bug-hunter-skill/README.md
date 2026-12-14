# bug-hunter-skill v2.0.0

A whole-codebase agent skill for finding existing defects across correctness, security, memory, concurrency, reliability, data integrity, performance, compatibility, operations, architecture and verification. Not a PR review or security-only audit. Inspired by [code-change-review-skill](https://github.com/OMG-Software/code-change-review-skill) and the investigation discipline of [adversarial-code-audit-skill](https://github.com/OMG-Software/adversarial-code-audit-skill), with independent general-purpose instructions and no runtime dependency on either.

## Install and invoke

Copy `skill/bug-hunter/` into your agent's skills directory (e.g. `~/.claude/skills/bug-hunter/` or `~/.agents/skills/bug-hunter/` where supported). Only that directory is installed. Start in the target repository and ask:

> Perform a Deep bug hunt across the entire codebase using bug-hunter. Investigate every applicable defect category and system invariant. Delegate independent hunting and verification where available. Preserve run state and report confirmed defects, quality risks and outstanding coverage gaps. Do not modify the repository.

Python 3.9+ is optional for helpers; Git is required for Git inventory. No third-party Python packages. Default target is current working tree; a named commit pins Git objects. Default profile Deep; Standard and Quick available. Focused mode for single hypotheses, Answer mode for methodology. Capability tiers T0–T3 and +S independent agents are separate from depth.

## Workflow

1. Setup/snapshot and permission policy.
2. Reconnaissance, architecture, contracts, invariants and external assumptions; import prior open findings.
3. Lead generation from source, static tools, history and test gaps.
4. Partition and hunt using twelve core categories, six mandatory sweeps, fifteen language/file-type and nine domain references.
5. Variant search and cascading failure composition.
6. Iterative independent coverage critique; reopen work, Deep requires extra final fresh critique.
7. Adversarial verification and historical reconciliation; E0–E3 evidence, stable root-cause fingerprints, confirmed/needs-validation/rejected/fixed/regressed states.
8. Reconcile and report; optional JSON/SARIF export. No claim of bug-free code.

Rigorous static proof can establish a defect when all material facts are known. Runtime-dependent claims require decisive evidence. Target is read-only by default; explicit authorization and isolation are required for execution. No automatic fixes, external publication or live testing.

## Persistent runs and helper commands

Run records default to `<target-parent>/bug-hunts/<repository>/run-<N>/`, outside the source tree. The coordinator checkpoints after each unit. A subsequent run revalidates previous findings, not just diffs. Resume after rechecking snapshot and resetting orphan assignments. `references/run-state.md` defines the schema and `assets/` provides templates. The bundled scripts do not execute the target.

```sh
python skill/bug-hunter/scripts/inventory.py --root /path/to/repo --output /tmp/hunt-inventory.json
# Add --ref main (or exact SHA) to inventory command for pinned Git inspection.
python skill/bug-hunter/scripts/run_state.py init /tmp/bug-hunts/repo/run-1 /tmp/hunt-inventory.json --profile deep --tier T0
# Agent fills the run records with evidence and performs investigation.
python skill/bug-hunter/scripts/run_state.py check /tmp/bug-hunts/repo/run-1
python skill/bug-hunter/scripts/run_state.py export /tmp/bug-hunts/repo/run-1
python -m unittest discover -s tests -v
```

`check` exits 0 for mechanically closed, 1 for open/inconsistent, 2 for malformed input. It checks inventory reconciliation, category/sweep obligations, verification gates, statuses, fingerprints, lineage, links and critique closure. It cannot prove evidence is true, verify permission, hash working-tree contents, or discover missing investigation units. Inventory path routing is heuristic. Working-tree content identity/drift and external assumptions must be checked by the agent, as must ignored first-party files, LFS/submodules and pagination. `export` can export verified findings from a structurally consistent partial run; it never overwrites existing exports. The v1 `check_coverage.py` remains available as a simpler ledger checker. v1 run records are not automatically migrated: create a v2 run and carry relevant findings with lineage.

## Repository layout

```
skill/bug-hunter/
  SKILL.md
  assets/             # plan and finding templates
  references/
    phases/           # recon, leads, chains, critique, history
    sweeps/           # mandatory general-purpose passes
    languages/        # targeted language guidance
    domains/          # targeted domain guidance
    core.md, coverage.md, investigation.md, verification.md, reporting.md
    execution.md, orchestration.md, run-state.md
  scripts/            # inventory, coverage, run-state validation/export
 tests/                # helper and packaging tests
 evaluations/                # manual behavioural scenarios and negative controls
../.github/workflows/bug-hunter-tests.yml  # monorepo CI
```

## Validation and limitations

Unit tests check the helper implementation and data consistency, not an LLM's actual defect discovery. `evaluations/cases.json` contains synthetic repository scenarios and negative controls. `evaluations/README.md` describes blind/manual adjudication, including comparison with v1 or a no-skill baseline. No model precision/recall, cross-platform execution isolation or real-world scale has been measured. Run the deterministic tests from this directory with `python -m unittest discover -s tests -v`. From the repository root, use `python -m unittest discover -s bug-hunter-skill/tests -v`. GitHub Actions runs the suite on Python 3.9 and 3.13. See [the evaluation protocol](evaluations/README.md) for blind model evaluations; these require a separate model run and adjudication. The skill is agent-driven, not a deterministic scanner or scheduler.
