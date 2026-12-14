# C Cpp

Load when the scoped component uses this language or domain. Apply relevant checks alongside the core taxonomy; establish actual version, configuration and contract.

- Lifetime and ownership: dangling references/views/iterators, invalidation on vector reallocation, moved-from use, object lifetime and placement new, RAII on error/exception, allocator mismatch, destructor/virtual destructor, initialization order and static shutdown.
- Arithmetic and layout: signed overflow, unsigned wrap, narrowing, shifts, alignment, padding, aliasing, endian, pointer provenance, bounds and size multiplication; verify exact standard and compiler assumptions.
- Concurrency: data races even on ordinary flags, memory orders and happens-before, lock order, condition-variable predicates, callback lifetime, signal safety, thread termination and exception handling.
- API and build: ABI across libraries, ODR, template instantiation/overload, noexcept, FFI ownership, macro/config differences, compiler/platform behavior, sanitizer exclusions. Trace actual types and ownership instead of assuming raw pointers are always wrong. If authorized use ASan/UBSan/TSan in separate suitable builds; a sanitizer pass is not proof.
