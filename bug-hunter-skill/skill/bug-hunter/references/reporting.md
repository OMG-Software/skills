# Reporting

Use the review skill's familiar priorities, adapted to existing software. No merge-blocking labels or change-attribution requirements.

| Priority | Definition |
|---|---|
| [P1] CRITICAL | Severe real harm under credible conditions, e.g. major compromise, irreversible widespread data loss or systemic outage. Urgent mitigation. |
| [P2] MAJOR | Material incorrect behavior, security exposure, data integrity or reliability/performance problem under realistic conditions. Prioritize remediation. |
| [P3] MINOR (Defect) | Established incorrect behavior with limited impact or uncommon trigger. Schedule remediation. |
| [P4] MINOR (Quality) | Concrete maintenance, testing, architecture or operability cost without demonstrated incorrect behavior. Separate from defects. |
| [P5] NIT | Style/taste only; normally omit, or aggregate if explicitly requested. |

Rate impact, likelihood, blast radius, reversibility and prerequisites. Do not equate a security category with critical severity. Do not inflate for a scanner alert or CI gate; if actual build/release is blocked, describe that as its own consequence. Choose lower defensible severity if evidence is ambiguous. Confidence is independent of severity. Leads may have provisional impact but must not be counted as confirmed.

## Report template

# Bug hunt: <repository/scope>
- Snapshot: <commit or observed working tree identity>; mode: <...>; date; plan status: completed/partial; verification policy.
- Summary: confirmed P1/P2/P3 counts, separate P4/P5 counts, unresolved leads; important systemic risks. A clean result means no confirmed defects found within performed work.

## Confirmed defects

### BH-001 — [P2] MAJOR — <specific outcome>
- Category: <taxonomy IDs>; component; primary `path:line-range`, related evidence references.
- Trigger and reachability: <concrete input/state/config/actor and path>.
- Expected vs actual: <contract citation and actual behavior>.
- Root cause and consequence: <causal chain, impact, affected variants, limits>.
- Verification: <static evidence or reproduction; counterarguments checked; independent/self; test run status>.
- Remediation: <minimal correct approach and appropriate abstraction; mention tradeoffs>; regression: <test oracle and trigger>.

## Confirmed quality risks
Same fields adapted to concrete cost; keep separate from defect counts.

## Unconfirmed leads
For each: ID, location, hypothesis, potential consequence, missing deciding fact, and how to settle it. Never present as confirmed.

## Coverage and limitations
Inventory total, fully inspected/partial/uninspected/excluded/unavailable counts; components, category applicability/status, boundary pairs; meaningful variant/config/platform coverage; exclusion reasons; generated/vendor/submodule handling; snapshot consistency; tests and tools (executed, unavailable, not authorized, failed); independence; residual risks and specific next steps. Link ledger if available. A plan completed is not proof of absence of bugs. If inventory reconciliation, source stability or required passes fail, label partial.

## v2 run reporting

Build REPORT.md from current structured records, not memory; reconcile counts with `run_state.py check`. Include run identity/profile/capability, actual scope/exclusions, snapshot and drift status, verified defects grouped by severity, separate verified quality, compound chains (cross-link component IDs, no double counting), unresolved candidates with decisive facts and safe tests, leads dispositions, rejected controls, historical open/fixed/regressed/not revalidated, actual tests/tools and skipped reasons, urgent notices, independent verification count, critique rounds and unfinished obligations. Include first_seen/fingerprint and E-level per finding; no severity for unconfirmed/rejected/fixed. A report may be partial with valuable confirmed findings. Quick is partial; Standard needs a stable critique, Deep two stable rounds and second-hunt evidence. Do not report a clean or closed plan if required obligations, unknown facts, source consistency or verification remain open. Export JSON/SARIF only if useful/requested; do not upload or publish. No status is upgraded in report; correct canonical record first. A mechanical pass is not evidence that narrative claims are true.
