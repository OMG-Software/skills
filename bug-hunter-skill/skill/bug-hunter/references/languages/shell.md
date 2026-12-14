# Shell

Load when the scoped component uses this language or domain. Apply relevant checks alongside the core taxonomy; establish actual version, configuration and contract.

- Quoting, globbing, word splitting, argument injection, option termination, command substitutions, exit codes, pipeline/pipefail, traps, subshell variables, partial failure and cleanup. Bash, POSIX sh, PowerShell and cmd differ; inspect actual interpreter.
- Unsafe temp files, symlink races, permissions/umask, path traversal, destructive operations, cwd assumptions, environment variables and secrets, signal handling, timeouts.
- PowerShell nonterminating errors, native exit codes, object vs string pipeline, scope and serialization; Windows quoting and path behavior. Build/CI inputs and external commands require trust boundary tracing. Never execute target scripts for inspection by default.
