# Rust

Load when the scoped component uses this language or domain. Apply relevant checks alongside the core taxonomy; establish actual version, configuration and contract.

- Unsafe contracts: raw pointer provenance, aliasing, lifetimes, Send/Sync implementations, FFI layout and ownership, MaybeUninit, pinning and drop order; verify all safe callers uphold unsafe preconditions.
- Correctness: release/debug overflow differences, lossy casts, indexing and unwrap/expect on reachable data, UTF-8 slicing, enum/state transitions, ignored Results, panic paths and unwinding across FFI.
- Async/concurrency: cancellation safety at await, locks across await, blocking executor threads, task leaks, channel closure/backpressure, select behavior, detached work, atomics and ordering.
- Build/compatibility: feature combinations, default features, target cfg, dependency versions, serde defaults/unknown fields, semver, MSRV. Consider Miri, clippy, loom and fuzzing if authorized; no assumption that safe Rust eliminates logic bugs.
