# Adversarial verification and evidence gate

A finding is an independently checkable causal claim. Severity is impact/likelihood, not confidence. Lack of disproof is not proof. The finding record and evidence level, not an agent's confidence or scanner rating, determine status.

## Procedure

1. Establish contract from explicit spec, actual supported workflow, language rule, or necessary safety invariant; mark inference and unknown intent. Quality findings establish concrete cost, not fabricated wrong behavior.
2. Give concrete trigger, configuration, input, initial state, allowed schedule, actor or platform; trace reachability from supported entry (library APIs included). Read actual types, definitions, overloads, wrappers, macros, registrations, pinned dependencies and counterpart. Trace through every decisive step to observable effect; cite file:line and snapshot.
3. List every load-bearing fact as established, unknown or refuted, with evidence. Search whole scope before absence claims: alternate guards, callers, registries, generated paths, ownership, cleanup, flags, constraints, other layers. Find strongest existing safeguard and attempt to refute: earlier validation, locks/atomicity, transaction rollback, idempotency, impossible input/schedule, deliberate tradeoff, bounded workload, dependency version or deployment differences. Record each disprove attempt and result. One refuted necessary fact rejects the claim unless revised and reverified.
4. Search lexical, structural and semantic variants, trace each reported instance. Check normal behavior and failure; propose smallest fix and regression test with a legitimate-use control. Do not patch target.
5. Independent verifier gets factual claim, raw source, relevant guidance and evidence, not original confidence. Re-read and challenge. Deep every candidate independently if +S; Standard at least critical/major/uncertain; Quick self-check allowed. Without subagents separate pass and disclose. Verify component findings before chains. A revised root cause/path/impact requires a new disprove pass. Resolve by facts not votes.

## Levels (not severity)

- **E0**: hypothesis/lead only; no complete source trace.
- **E1**: source-proven, all decisive links established from pinned source/spec or explicitly attested conditions, with exact citations and static proof. Owner attestation is conditional evidence, not runtime observation; unknown external assumptions remain blockers.
- **E2**: E1 plus trusted tool output supporting the specific causal claim; a scanner hit alone is E0. Record tool/version/rule/command/snapshot and path.
- **E3**: completed, authorized isolated reproduction showing wrong result or concrete cost. Record exact input hash, command, snapshot, expected/observed effect, exit status, reached assertions, environment, controls/limits and approval. Interrupted/timed-out build, planned test, untrusted log, or absence of errors does not establish E3. A completed expected crash with diagnostic may qualify. A local test cannot settle unrelated deployment assumptions.

E1/E2 can confirm even memory, concurrency or parser defects **only** if all decisive facts are established and the failure follows from checked semantics, including a feasible interleaving where relevant. Example: a reachable unconditional double free from source and allocator contract; lock-order cycle is only proof if both tasks can actually hold their first locks and wait on the second concurrently. Do not confuse deadlock potential with demonstrated reachable schedule. Require decisive dynamic/other appropriate evidence for claims depending on unobserved scheduling, library internals, optimization, memory layout, real workload/latency or external deployment; mark `runtime_required` when actual reproduction is necessary. E1/E2 confirmation requires a written static proof rationale that establishes the path without relying on unknown runtime facts. No blanket E3 mandate by bug class, no lower bar because execution denied. Quantitative performance claims require measured evidence or mathematically established bound with supported scale; no fabricated benchmark. Exact dependency behavior from pinned source or official versioned docs, not memory. If unknown, remain needs-validation.

## Verdicts

- proposed: candidate awaiting verification; no severity.
- confirmed: E1+ sufficient, all material facts established, disprove pass complete, runtime-required implies E3; assign severity after verdict. No blocker.
- needs-validation: coherent hypothesis with specific decisive unresolved fact or required reproduction, and safe next check; no severity. E0 may remain here only as a clearly bounded hypothesis, not an established defect.
- rejected: evidence refutes necessary link or alleged wrong behavior; record reason/citation and no severity.
- fixed: previous established defect, current behavior proved corrected on all relevant variants; no severity. Not found, out-of-scope or unknown is not fixed.
- regressed: previously fixed and current confirmed defect; same evidence bar as confirmed, with lineage.

Keep every verdict in run-owned finding record. A bug with unknown trigger/intent stays unconfirmed. Quality (P4/P5) stays separate from defects (P1–P3). Record independence and limitations. See [run-state.md](run-state.md) and [finding-template.json](../assets/finding-template.json).
