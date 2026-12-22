# ASERF implementation backlog

Status: normative roadmap **planned**; E01–E10 have scoped private implementations through Phase 5B. See PHASE-5B-GATE.md for actual dispositions. General application completion, verified independent review, live restore/version transformations and subsequent epics remain planned. The normative functional/non-functional requirement register and 36 acceptance scenarios are in `contracts/v1/requirements-register.json`; every requirement is assigned an epic. Scenario links are planning pointers, not proof of coverage. Phase 1 work is broken down into implementable increments with test gates. No estimate is a calendar commitment.

## Epic sequencing and release targets

| Epic | Deliverable | Dependency | Release / phase | Exit evidence |
|---|---|---|---|---|
| E01 | Package, CLI admission, schemas, DTO/errors, doctor | Phase 0 | v1.0 / Phase 1 | install and offline contract tests |
| E02 | Identity, storage, locks, events, integrity, backup/migration | E01 | v1.0 foundation, later continuity | project isolation, crash/revision/idempotency tests |
| E03 | Task lifecycle, scope, risk, requirements, plans, decisions | E01/E02 | v1.0 / Phase 2 | transition and schema tests |
| E04 | Policy, authority, approval, deny precedence | E02/E03 | v1.0 / Phase 2 | negative authorization suite before runner |
| E05 | Skill registry, resolution, instructions and context | E01–04 | v1.0 / Phase 3 | 34 complete manifests and context tests |
| E06 | Memory, provenance, retention, data minimization | E02/E04/E05 | v1.0 / Phase 3 | cross-project, secret fixture, stale memory tests |
| E07 | Repository observation and drift | E02/E04 | v1.0 / Phase 4 | baseline/diff, concurrent edit detection |
| E08 | Native verification, profiles, pending invocation and receipts | E04/E07 | v1.0 / Phase 4 | no shell, failure/timeout/missing checks |
| E09 | Checkpoint, recovery, handoff, backup/restore | E02/E03/E07/E08 | v1.0 / Phase 5; recovery enhancements 1.1 | interrupted task and resume scenarios |
| E10 | Review, findings, trace, completion and evaluation | E03/E07/E08/E09 | v1.0 basic, v1.2 expanded | criterion and completion gate suite |
| E11 | Generic CLI adapter; later host-specific | E01/E04/E09 | v1.0 generic; v1.1 host; v2 optional extensions | verified capability matrix |
| E12 | Optional SQLite projection | E02 stable | v1.1 | rebuild/consistency and performance |
| E13 | Release tests/docs, benchmark and pilot | all applicable | v1.0 and v1.2 | package checks, synthetic e2e, owner review |

## Phase 1 actionable work items

Phase 1 target is the product foundation, **not** workflow automation or native process execution. No policy bypass by temporary scaffolding.

| ID | Work item | Dependencies | Acceptance criteria | Est. developer-days |
|---|---|---|---|---:|
| P1-001 | Initialize package metadata and src/aserf structure; select pinned build/test dependencies through review | Phase 0 gate | Installable local package from approved assets; Python runtime checks; no network in tests; license metadata private/no public promise | 1 |
| P1-002 | Implement domain IDs/enums, strict DTO/JSON parsing and errors | P1-001 | reject duplicate keys, unknown fields/major, invalid UUID/time/digest; envelope fixture parity | 1–2 |
| P1-003 | Offline JSON Schema registry and catalog loader | P1-002 | local resource resolution only; no remote fallback; validate args/result by tool ID and version | 1 |
| P1-004 | Canonical JSON digest helper and record revision contract | P1-002 | golden Unicode/digest test, reject floats/duplicates, preserve raw bytes for artifact hash | 1 |
| P1-005 | Project identity, root/state locator and path validation port | P1-002/004 | distinct IDs, canonical paths, reject cross-project/path escape incl. symlink/junction fixtures; external mapping explicit | 1–2 |
| P1-006 | Project/config/policy initialization preview and conflict detection | P1-003/005 | explicit approved root, no overwrite; idempotent init preview; project digest; no unapproved file changes | 1–2 |
| P1-007 | State transaction port and filesystem staging/commit design | P1-004/005 | commit manifest, immutable record revisions, verified paths, simulate interrupted staging/commit; documented FS limits | 2–3 |
| P1-008 | Locking, optimistic revision and idempotency ledger | P1-007 | conflicting revisions fail, duplicate request dedupe, invalid same-key payload conflict; stale lock recovery rule | 1–2 |
| P1-009 | Local audit/event and structured diagnostic service | P1-007/008 | correlation/sequence/digest/reason; redacted, no raw output; broken reference fail-closed | 1 |
| P1-010 | CLI bootstrap: project inspect/init dry-run, config validate, doctor, state check | P1-003/006–009 | JSON stdout/error mapping, safe read-only operation, no install/run on doctor, unavailable capabilities marked | 1–2 |
| P1-011 | Test harness and Windows/Linux path/FS matrix | P1-005–010 | test temporary repos, offline unit/contract/integration; actual OS claims based on tested results | 1–2 |
| P1-012 | Phase 1 documentation, checkpoint, gate review | P1-001–011 | exact changes, tested vs not-tested, known limits, requirements trace and Phase 2 readiness | 1 |

Estimates are preliminary single-developer effort ranges; update once OS/filesystem compatibility and dependency policy are confirmed. Phase 1 totals may exceed the earlier high-level master estimate because the work items explicitly include contract and security validation.

## Release-blocking Phase 1 negative gates

- AC-01 cross-project references; AC-02 config conflict; AC-03 schema/version rejection.
- AC-07 lexical/actual root escape across supported environments.
- AC-18 crash and AC-29 idempotency; AC-25 offline.
- No native arbitrary process capability, host editing, database connection, network/model API or deployment exposed.
- P1-012 evidence report must explicitly mark all other AC scenarios planned/not-run.

## Deferred and open

Extend proposed reference memory, instruction review and data minimization beyond Phase 3; all host adapters other than generic in 1.1; optional index in 1.1; MCP/vector/routing in 2.0. T52 direct change.apply deferred. R4 and external export denied by v1 design. License and actual organizational approvals before publication/managed pilot. Exact native commands only after scoped consumer discovery and authorization.
