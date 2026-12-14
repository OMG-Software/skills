# Go

Load when the scoped component uses this language or domain. Apply relevant checks alongside the core taxonomy; establish actual version, configuration and contract.

- Nil interface vs nil pointer, typed nil errors, zero values, slice aliasing and append, map lookup presence, range and closure semantics at the actual Go version, integer conversion and byte/rune confusion.
- Goroutine lifetime, cancellation/context propagation, channel close/send ownership, select starvation, WaitGroup ordering, lock copying, map races, timer cleanup, resource leaks and error paths.
- HTTP body closure, context timeouts, deferred cleanup in loops, errors.Is/As and wrapped errors, partial io reads/writes, JSON zero vs absent values, SQL rows.Err and transaction handling.
- Build tags, OS-specific implementation, module versions, cgo ownership. Authorized race detector and fuzz tests complement static verification.
