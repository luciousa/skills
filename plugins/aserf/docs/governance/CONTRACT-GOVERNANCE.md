# Contract change governance

Baseline 1.0.0 establishes versioned design contracts. Do not alter canonical field meaning, record IDs, tool IDs, skill IDs, guard meanings or security defaults without ADR, impacted requirements/tests, migration/compatibility plan and owner review. Security fixes may require new major schema and a block on unsupported older data. Unknown major is denied; unknown fields of closed records also denied until explicit migration/compatibility support. Additive fields are not automatically compatible with closed schemas: support old/new readers through explicit schema versioning and conformance tests.

Document changes with stable ID, previous/new version, compatibility effect, migration test, security review and rationale. The master specification snapshot is not silently edited; corrections are recorded as ADR or approved revision. Re-run design validator and regenerate checksum manifest after authorized changes.

A decision status in documentation is not runtime approval. The user's master approval authorized Phase 0 preparation; Phase 1 application code changes and external account/repository publication require separately scoped authorization.
