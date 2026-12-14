# Schemas

Load when the scoped component uses this language or domain. Apply relevant checks alongside the core taxonomy; establish actual version, configuration and contract.

- Wire and schema contracts: field presence/default/nullable semantics, required additions, field numbering and reuse, enum unknown values, unknown fields, discriminators, type narrowing, numeric precision and canonical encoding.
- Compare schema to generated code, validators, runtime serializers, clients and persisted values; test old/new producer-consumer combinations and round trips. Check GraphQL authorization/resolver cost and schema migrations, API versioning and error contracts.
- Inspect generator version/config and generated output for drift; do not assume code was regenerated. Treat compatibility promises and actual supported clients as evidence.
