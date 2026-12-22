# Phase 2 validation ledger — version 0.2.0

Date: 2026-12-20 | Linux, Python 3.12.16; dependencies preinstalled (jsonschema 4.26.0, referencing 0.37.0, setuptools 84.2.1, wheel 0.48.0). All tests use synthetic local fixtures. No dependency download or external provider call.

## Source execution

- Phase 1 regression: **95 passed**; full verbose log PHASE-2-REGRESSION.txt.
- Phase 2: **48 passed**, verbose log PHASE-2-UNIT-TESTS.txt.
- Phase 0 design recheck: PASS, PHASE-2-DESIGN-RECHECK.txt; 34 schemas, 52 tool contracts, 34 skill IDs, six modes, 87 edges, 50 FR/26 NFR and 36 *planned* acceptance scenarios. This is a design check, not execution of the 36 release scenarios.

## Test families and scope

- Task lifecycle graph, revision conflicts, exact task and project association, terminal behavior, approval expiry boundary; no fabricated completion.
- Exact scope admission, classification, deny globs, symlink, missing scope and attestation, monotonic risk, snapshot change between preview and commit/approval, deleted file assessment.
- Required criteria and requirement coverage, DAG cycles, foreign requirement, out-of-scope paths, replan and requirement invalidation, proposed decision status.
- Missing, denied, superseded, expired, stale and revoked approvals; R3 unsupported; raw mutation and forged actor input blocked; exact proposal confirmation including positive PTY and noninteractive rejection. PTY is synthetic, not proof of human identity.
- Policy decision includes structured reasons, approval-required outcome, deny precedence and successful read-only assessment. Native commands, deployment, external and restricted-data paths denied.
- Immutable semantic replay detects altered records even when one record and manifest hashes recomputed; exact-idempotency replay, conflict of two proposals, retained stage and postpublication replay; Phase 1 prefix validated and old reader fails closed after new journal. Phase 1 tests additionally exercise real abrupt Python child exit, link/path protections, concurrency and legacy storage. No real power-loss, hostile process or network-FS test.

## Master acceptance scenario trace

| Scenario | Disposition / residual |
|---|---|
| AC-04 | Scoped PASS, PLAN_ONLY mutation scope blocked; no app mutation exists |
| AC-05 | Scoped PASS, missing approval blocks planned implementation marker |
| AC-06 | Scoped PASS, replan invalidates earlier approval |
| AC-07 | PARTIAL, lexical and Linux symlink fixture, Phase 1 path/hard-link coverage; Windows junction/NTFS untested |
| AC-08 | PARTIAL, unknown native catalog command denied; no actual argv runner exists |
| AC-09 | PARTIAL, manual attestation/deny union, automatic hostile instruction review deferred |
| AC-15 | PARTIAL, missing planned coverage blocked; actual trace/evidence completion deferred |
| AC-16 | Scoped PASS, raw/forged actor not authority and noninteractive apply denied; actual organizational identity not tested |
| AC-18 | Scoped PASS, stage/publish interruption replay; actual disk power loss not tested |
| AC-30 | PARTIAL, same core reducer; no live host adapters |
| AC-31 | PARTIAL, plan-only proposals; completion unavailable |
| AC-32 | NOT RUN, full workflow needs actual changes, verification, review and completion |
| AC-35 | PARTIAL, revoked approval blocks subsequent progression, no real consequential action or recovery to reconcile |
| Other master ACs | Retain prior Phase 0/1 dispositions; no full release test claim |

## Build and platform

Private wheel build/install uses no-index/no-deps with installed build tools. See PHASE-2-BUILD.txt and installed-wheel logs. Linux only; Windows, macOS, external host adapters, actual organizational authority, native verification, encryption/retention, full policy inheritance, Git inventory, recovery and final evidence are pending. No enterprise/security certification. The framework never edits application source or runs a native command; synthetic Python subprocesses are test-only.

**Installed wheel result:** 95 Phase 1 and 48 Phase 2 tests passed (143 total) from outside the source working directory. Package import path and version verified. The wheel archive passed integrity inspection, Python modules and all 41 normative JSON resources match the reviewed source byte-for-byte. Tests and build evidence accompany this package. Combined source and installed-wheel runs: 286 passing test executions, representing 143 distinct tests.
