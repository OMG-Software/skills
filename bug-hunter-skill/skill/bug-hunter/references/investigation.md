# Investigation playbook

## Build a model before searching

Enumerate build targets, exported symbols, routes/RPC handlers, CLI commands, scheduled work, message consumers, startup hooks, plugins, storage engines and privileged operations. Identify concrete trust and consistency boundaries. Cross-reference tests and docs to learn supported behavior; neither is automatically correct. Record an invariant, its enforcing code and all paths that can change its state. Treat a missing guard as a hypothesis until all relevant alternate guards have been examined.

## Work a component

- Read declarations, implementations, configuration and callers. Include helper functions even when owned by a different investigator. Inspect uncommon branches and dependency errors. Record inspected paths and applicable categories.
- For each operation sketch preconditions, state transitions, return/exception paths, side effects, and postconditions. Ask whether failure after any side effect leaves a valid state and whether a retry repeats it safely.
- Build concrete examples at boundaries; reason with actual types, units and values. For concurrent code sketch two or more allowed interleavings, synchronization edges and observed state. For lifetime bugs show who owns and who can access after release. For performance derive work and storage as input grows and relate to realistic bounds.
- Trace sensitive operations backward to every relevant entry point and inputs forward through validation, normalization, authorization, transformations, storage and external effects. Check guards on every path and verify that identity/data cannot change between the check and use.
- Compare independent implementations and fallback paths; disagreement is a lead, not proof. Read tests for real behavior and missing or incorrectly encoded assumptions. Explore known bad patterns across the entire scoped repository, not only current files.

## Select dynamic techniques only if authorized

| Technique | Useful for | Evidence limit |
|---|---|---|
| Unit/integration tests | Concrete triggers, API mismatches, failures | Existing green tests are not proof of completeness. |
| Property/model testing | Round trips, invariants, state machines | Define oracle from independent contract; bounded cases. |
| Fuzzing | Parsers, codecs, malformed inputs | Record seed/corpus, build flags, limits and reproducibility. |
| Sanitizers | Memory safety, races, undefined behavior | Report exact configuration; absence of reports is weak evidence. |
| Static analysis | Potential paths, taint, lifetime, quality | Resolve false positives, version/config and reachability. |
| Fault injection | Crash windows, timeouts, partial writes, retry | Use disposable synthetic state; model actual dependency semantics. |
| Controlled load/benchmarks | Resource bounds, complexity, latency | Record environment and scale; no live production stress. |

First inspect the commands and environment. Use resource limits and isolation. Do not run target-controlled code on a credentialed host by default. If not permitted, leave tests not run and perform static proof where possible.

## Closure and recurrence

For every verified defect, identify the root cause, search analogous code and determine whether the fix belongs at a common abstraction or separate callers. Do not extrapolate unverified variants as findings. Revisit entry points, state transitions, rare configs and file coverage. If budget or context runs out, checkpoint the ledger and prioritize specific unfinished tasks rather than claiming comprehensive success.

## v2 invariant hunt loop

For each stable unit state a precise contract or measurable quality cost; record its source and supported conditions. Locate the strongest safeguard first (type, caller, constraint, transaction, wrapper, contract), then challenge right value/object/time/path/meaning and behavior on error. Trace forwards and backwards; use ordinary cases before boundary, failure, concurrent and lifecycle cases. Try to falsify the hypothesis immediately. A hold result names the actual control and source; a rejected lead has a reason. For a candidate use the finding schema, search lexical/structural/semantic variants, record minimal repair and regression oracle (both failing scenario and legitimate behavior). New uncovered paths become units, not untracked detours. Persist each unit. Follow dedicated leads, chains and critique references for system-wide closure.
