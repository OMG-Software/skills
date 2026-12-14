# Infrastructure

Load when the scoped component uses this language or domain. Apply relevant checks alongside the core taxonomy; establish actual version, configuration and contract.

- Docker context/secrets, base image and package versions, build stages, user/capabilities, writable filesystem, exposed ports, health checks, signals and PID 1; inspect actual runtime overrides.
- IaC desired vs actual state, plan/apply assumptions, network and IAM scope, public access, deletion protection, secret handling, drift and dependency ordering.
- Kubernetes selectors, service ports, readiness/liveness/startup, rolling updates, resource limits, volumes, RBAC, network policies, probes and termination. Helm value precedence and template edge cases.
- CI trust boundaries, untrusted PR input, token scopes, artifact/cache poisoning, pinning, matrix gaps, skipped gates, reproducible packaging, signing and rollback. Read configs; never execute target infrastructure or workflow jobs by default.
