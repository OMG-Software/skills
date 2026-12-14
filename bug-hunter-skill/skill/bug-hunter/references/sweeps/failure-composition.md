# Mandatory sweep: failure composition

Ask what happens when failure occurs during recovery, timeout after commit, retry after cancellation, partial upgrade, stale read followed by write, background cleanup before acknowledgment, resource pressure while handling errors, or several services share a failed dependency. Combine normal events and defects only when preconditions coexist; verify every link. Use the dedicated chains phase. Look for system-level consequences missed by local inspection; don't multiply hypothetical failures without evidence.
