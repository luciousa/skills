# Phase 1 — Project and Core Infrastructure: scoped completion

Date: 2026-12-20. Owner authorized Phase 1. **Result: implementation complete for the scoped private Linux foundation; cross-platform/enterprise assurance remains open.** Product development build 0.1.0; normative approved schema version 1.0.0 unchanged. Not v1.0 release.

## Work item acceptance

| ID | Disposition | Implemented / validated |
|---|---|---|
| P1-001 | PASS, tested environment | src layout, private wheel, local install/observed pinned deps; no third-party install |
| P1-002 | PASS, scoped | strict JSON/DTO/typed error enums; invalid UUID, time, schema and numeric shapes rejected |
| P1-003 | PASS | offline registry; 34 schemas and 52 catalog args/success payload checks; unknown remote ref rejected |
| P1-004 | PASS | canonical SHA-256 golden Unicode vector, rejecting floats/duplicate keys, raw byte hashes |
| P1-005 | PASS on Linux; Windows pending | explicit root identity, canonical guard, copy/cross-project denial, lexical and actual link tests |
| P1-006 | PASS | deterministic read-only proposal, local terminal apply, marker and private ignore boundary, conflicts preserved |
| P1-007 | PASS on tested local filesystem | stage + atomic directory publish; 3 records per transaction, sync and interruption tests |
| P1-008 | PASS | exclusive writer lock, no automatic stealing, revisions, same-request replay/conflict |
| P1-009 | PASS, scoped | bootstrap receipt and sequenced minimal event/digest chain, semantic references, controlled errors |
| P1-010 | PASS | five bootstrap tools and read-only raw request mode; no runtime runner |
| P1-011 | PARTIAL platform matrix | 95 tests source + 95 installed wheel, Linux; Windows/macOS and other Python versions not run |
| P1-012 | COMPLETE design/engineering handoff | Phase 1 report, checkpoint, limits and requested Phase 2 scope |

All planned Phase 1 code/fixture work delivered. P1-011 actual Windows/Linux matrix is not fully satisfied; Linux passes; real Windows validation must precede claims or consumer Windows/enterprise reliance. This does not imply Phase 2 is already approved.

## Source and normative contracts

- Approved master unchanged, SHA-256 verified; all Phase 0 schemas/contract catalogs unchanged.
- Four new ADRs (019–022): bootstrap/root/consent, filesystem transaction/locking, package/dependency/runtime versions, bootstrap CLI/receipt semantics. These refine the approved design and record the stable preview proposal digest in existing contract field with warning.
- Private package v0.1.0, final local wheel with packaged normative resource copies checked byte-for-byte. No remote or public license.
- No process execution in product source (only test harness synthetic Python children), no workflow or approval engine, host hooks, external provider, database or consumer repo edits.

## Checkpoint / next state

Phase 1 implementation and validation artifacts are the handoff checkpoint. Pending runtime actions: none. Pending roadmap items: actual Windows/NTFS/junction testing, later managed authority/organization review, dependency/license/distribution review before release. Phase 2 requires explicit authorization and should start with the provided bounded plan in [Phase 2 handoff](PHASE-2-HANDOFF.md). Do not start Phase 3 automatically.

See [validation ledger](../qa/PHASE-1-VALIDATION.md) for actual tests and unrun master acceptance scenarios. See [usage guide](../architecture/PHASE-1-USAGE.md) for local state and failure recovery constraints.
