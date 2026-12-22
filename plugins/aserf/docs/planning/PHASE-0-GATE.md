# Phase 0 architecture foundation — decision and gate

Date: 2026-12-20. Status: **design foundation prepared and validated; ready for separately scoped Phase 1 implementation authorization.** No runtime implementation, consumer integration, published repository or security assurance is claimed.

## Approved direction and scope

The owner approved the master implementation specification and asked to proceed with Phase 0. The repository includes the approved source snapshot unchanged, detailed ADRs, normative schemas and catalogs, governance documents and a Phase 1 implementation plan. This package is a standalone local repository scaffold; no remote has been created. Phase 0 is design-only. The local repository has reserved runtime module directories and a design validator; no ASERF runtime code.

## Master open-decision disposition

| Master ID | Phase 0 decision | Remaining gate |
|---|---|---|
| O-01 skills | Adopt proposed 34 catalog IDs/names (ADR-003) | Exact prior historical inventory not recovered; later discrepancy needs ADR |
| O-02 canonical state | Filesystem JSON/transaction, SQLite derived optional 1.1 (ADR-005) | Atomic behavior tested in Phase 1 |
| O-03 package | src/aserf (ADR-013) | Packaging/resource test |
| O-04 Python | Target 3.11+; Phase 0 checked on actual available Python (ADR-004) | Compatibility matrix and pinned dependencies |
| O-05 license/distribution | Pending; no public license grant or remote publication (ADR-018) | Owner decision before distribution/release |
| O-06 approval authority | Personal local explicit consent; managed verified organizational authority (ADR-015) | Enterprise approval integration not yet designed/tested |
| O-07 retention | Conservative defaults, managed restrictions narrow (ADR-016) | Organizational review before managed use |
| O-08 host priority | Generic v1.0; native 1.1 capability-first (ADR-008) | Authority/actual host tests |
| O-09 commands | No consumer commands activated; inspect actual approved repo later (ADR-006) | Profile implementation and validation |
| O-10 mutation | T52 deferred, observed diff only and later supported hooks (ADR-017) | No universal real-time prevention |
| O-11 external | Optional v2.0; v1 offline and no egress (ADR-011) | Separate architectural/security review |
| O-12 isolation | No untrusted native execution without externally demonstrated appropriate isolation (ADR-006) | Test approved process environment before runner/pilot |
| O-13 targets | Master proposed metrics retained; not measured (ADR-018) | Choose hardware/fixture and test later |
| O-14 shared state | Runtime local; only explicit sanitized shared docs (ADR-009/016) | Team-wide authority design deferred |

## Phase 0 acceptance ledger

| Gate | Disposition | Evidence |
|---|---|---|
| Approved intent preserved | Present | Master snapshot plus checksum |
| Standalone architecture and package layout | Present | README, architecture baseline, ADR-013 |
| Decisions and security limits documented | Present | 18 ADRs, invariants, policy, threat model |
| Normative contract shapes | Present | 34 JSON schemas, 52 tool input/output entries, workflow and error catalogs |
| 34 initial skill IDs and profile/adapter direction | Present | skill/profile/adapter catalogs; full skill manifests Phase 3 |
| Requirements/scenarios mapped to backlog | Present | 50 FR, 26 NFR, 36 AC register; work breakdown |
| Fixture-based design QA | See QA report | schema/fixture/catalog consistency and digest validation; not runtime tests |
| Phase 1 scope and exit conditions | Present | Phase 1 handoff; 12 work items |
| Remote/license/managed approvals | Pending/unneeded for synthetic Phase 1 | Release/enterprise gates, not silently granted |

## What is intentionally not done

No implementation of CLI, filesystem transactions, process runner, skills, host hooks, model calls, databases, external APIs, production or consumer project changes. No claim of complete runtime path containment, actual cryptographic approval assurance, OS coverage, JSON semantic enforcement, performance, or release readiness. Schema validation proves only structural consistency of examples. Several open decisions deliberately remain pending for release/managed use; they do not block a synthetic, private Phase 1 on the approved standalone repository.

**Next action:** explicitly authorize the scoped Phase 1 handoff, then validate the actual development environment and execute work items P1-001 through P1-012, one evidence-backed increment at a time.
