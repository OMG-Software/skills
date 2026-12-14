# Core defect taxonomy

Apply to every component. Ask what can go wrong and under what supported conditions. Use the specialist references for concrete idioms. A category is a search obligation, not a claim that a bug exists. Document non-applicability.

| ID | Category | Search for |
|---|---|---|
| COR | Correctness and algorithms | Missing/incorrect branches, inverted predicates, off-by-one, empty/maximum input, nullability, equality, rounding, precision, overflow, wrong units, encoding, nondeterminism, invalid assumptions, stale derived state, malformed or truncated inputs, copy/paste errors. |
| CONTRACT | Requirements and interface fidelity | Invariants, documented behavior vs implementation, incomplete features, inconsistent defaults, error semantics, missed consumers, mismatched schema/ABI/protocol, wrong ownership, unsupported states; infer intent cautiously. |
| SEC | Security and privacy | Authentication/authorization, tenant isolation, privilege escalation, injection, traversal, unsafe deserialization, parser confusion, SSRF, cryptography/key handling, trust boundaries, secrets/logging, replay, impersonation, timing, unsafe defaults, supply chain, retention and deletion. Trace actual sources, controls and sinks. |
| MEM | Memory and resource safety | Use-after-free, lifetime/aliasing, double free, invalid reads/writes, uninitialized state, undefined behavior, unsafe FFI, leaks of memory/handles/files/connections/tasks, exception/cancellation cleanup. |
| CONC | Concurrency and distributed state | Data races, atomicity, TOCTOU, deadlocks, lock order, starvation, memory ordering, reentrancy, lost wakeups, unsafe publication, stale caches, distributed ordering, leases/fencing, split brain. |
| REL | Reliability and recovery | Fail-open, silent errors, bad retries, timeouts, cancellation, partial success, crash consistency, startup/shutdown, error propagation, fallback behavior, recovery loops, retry storms, dependency outages. |
| DATA | Data integrity and persistence | Transactions, isolation, uniqueness, lost updates, idempotency, durability, consistency, corruption, migrations, reconciliation, backup/restore, retention, serialization, data loss, orphan records. |
| PERF | Performance and scalability | Algorithmic complexity, N+1, blocking I/O, excessive allocations/copies, unbounded queues/cache/input, fan-out, contention, memory pressure, thundering herds, cache invalidation, realistic load and limits. Prove meaningful cost. |
| COMPAT | Compatibility and portability | Version skew, wire/ABI/API, schema evolution, rolling upgrade, feature flags, OS/filesystem/locale/timezone/architecture, platform defaults, library behavior at pinned versions. |
| OPS | Configuration, deployment and operability | Invalid defaults, precedence, missing config validation, permissions, health/readiness, alerts, logging, metrics, deploy/rollback, CI packaging and release, disaster recovery, dependencies, observability leaks. |
| ARCH | Architecture and quality | Wrong altitude or duplicated responsibilities, divergent duplicate logic, circular dependencies, coupling, overengineering, dead code, misleading names, inconsistent abstractions, maintainability or operability cost. Defect only if wrong behavior demonstrated; otherwise quality. |
| TEST | Verification and documentation | Missing coverage of high-risk paths, tests asserting wrong outcomes, skipped/disabled checks, vacuous assertions, flaky timing, mocks hiding real behavior, test isolation, dangerous documentation, misleading examples. Missing tests alone are quality, not proof of broken behavior. |

## Universal adversarial input matrix

Empty, singleton, max/max+1, negative, zero, overflow, NaN/infinity, duplicate, reordered, malformed, truncated, unknown enum/version, Unicode normalization and invalid encoding, case and locale differences, missing/extra fields, expired credentials, stale state, invalid configuration, partial reads/writes, dependency error, disconnect, slow peer, concurrent callers, retry/replay, cancellation, restart, upgrade, capacity exhaustion. Choose relevant cases and derive concrete inputs from actual contracts. Include normal inputs; obvious everyday bugs matter too.

## Interface and invariants

Compare each relevant pair in both directions: caller/callee; API client/server; producer/consumer; cache/source; serializer/parser; writer/reader; database/schema/model; authenticate/authorize; allocate/release; acquire/release; register/unregister; create/delete; start/stop; migration/rollback; request/response; validator/actual sink; documented contract/implementation; policy/enforcement; config parser/consumer; backup/restore. Investigate across languages and deployment units, including indirect dispatch, registration, generated implementations and external dependencies. Track ownership, lifetime, units, identity, allowed transitions, authority, limits and failure semantics at each boundary.
