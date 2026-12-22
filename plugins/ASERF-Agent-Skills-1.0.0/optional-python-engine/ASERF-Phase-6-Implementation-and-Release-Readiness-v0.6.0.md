# ASERF — Phase 6 implementation and release readiness
**Release:** 0.6.0 (private alpha) • **Date:** December 20, 2026 • **Owner:** Lucio A. Da Silva

## Executive decision
The remaining approved closed-synthetic implementation work is consolidated into Phase 6. No additional numbered subdivision is introduced. The closed synthetic implementation, same-head repair, and inert backup-envelope migration have been implemented and executed against both source and an installed wheel. **Synthetic milestone: PASS. Master §19.7 v1.0 release gate: NO-GO.** This is a private candidate, not v1.0 and not an authorization to use an actual personal, CCPS, enterprise or production repository.

This report supersedes the prior 0.6.0a1 scoped readiness report for the capabilities addressed. The master architecture and all prior archives remain intact. Phase 7 is not begun. Remaining release conditions are listed once below and should not be interpreted as new implementation phases.

## 1. Baseline and deliverables
Previous baseline: the exact 0.6.0a1 source archive SHA-256 `2176fd36b14b292d8669eb272b3452fcd6a0d27ad9913909fd900eb66f5eb870` and installed-wheel release SHA-256 `930c1ed89b1d108e6cdab6653f2cd3a78868e8b98e6ab2b58ce101857f82e55e`. Baseline manifest validated before modifying the extracted working copy. No prior release overwritten.

| Artifact | SHA-256 / content |
|---|---|
| ASERF-Phase-6-Implementation-and-Release-Validation-v0.6.0.zip | `ebb1b236458fa08fcdc5be6fef39f4c4d58229e518bb2bc0d45fc4d7a95f95c3`; 569 entries (568 manifest-covered files); CRC and manifest verified |
| aserf-0.6.0-py3-none-any.whl | `848570438ab231ecdd46deba5c372be0098075c6127cc3a227f1eae59697ff06`; 44 Python files byte-identical to the source tree |
| This report | Release decision, results, limitations and reproducibility |

The source archive contains implementation, prior code/contracts and documentation, 28 new tests, two reproducible installed CLI pilot drivers, ADRs 044–046, operating guide, validation ledger, raw CLI/test/installation/uninstallation evidence, and full SHA-256 manifest. It excludes virtual environments, Git fixture repositories, transient build/cache directories and private keys.

## 2. Implemented functional scope

| Capability | Actual behavior |
|---|---|
| Fixture scope and authority | Exact known original fixture, explicit generic synthetic initialization, R2 IMPLEMENT, exact one-file scope, fixed requirement and three criteria, current plan approval. Denies unrelated paths and preseeded corrected source. |
| Mediated mutation | Confirm exact proposal; commit pending invocation before effect; verify current Ed25519 approver signature; bounded compare-and-set reobservation; atomic Linux exchange; preserve displaced source bytes; verify after evidence and unchanged Git HEAD/index; no automatic effect retry. |
| Verification | Fixed isolated native Python fixture assertions. Validate accepted changeset, current scope/plan/signature, executable binding and repository state before/after. Failed/unknown/pending checks cannot promote. |
| Distinct synthetic review | Owner explicitly enrolls two distinct Ed25519 public keys. Signed mutation and signed review are domain-separated and bind the exact subject, expiry, role, nonce, approval and current provenance. Revocation and stale/replayed/forged signatures block. Possession of separate test keys does not authenticate human identities. |
| Delivery | Actual accepted changeset, native receipt, distinct signed review, three required trace records, readiness and final exact confirmation. Rejects missing trace, rejected review, revoked authority, source mode drift and unresolved effects. Only exact fixture can finish with application_verified=true; human_identity_verified=false. |
| Active journal repair | Verified same-root backup, identical transaction directory set and intact byte-identical committed manifests. Stage matching payloads, atomically exchange journal directory, retain displaced generation. Reject older/newer histories, differing manifest, extra data and no-op. Pending partial operation stops writes; exact before/after reconciliation records outcome rather than retrying. |
| Backup envelope migration | Convert verified v1 path-oriented metadata copy to distinct inert v2 indexed, content-addressed blobs; preserve lineage, validate hashes, reconstruct and replay unchanged canonical records with same root/project/policy/head. Partial target fails inspection. Original v1 backup retained. Canonical records remain schema 1.0.0. |
| Release and removal | Offline wheel build/install using already present dependencies. Source and installed regression tests. Dedicated venv removal leaves both fixture repositories and metadata unchanged. |

## 3. Test results
All final test invocations ran against source and installed wheel respectively; import of installed package verified in the venv outside source PYTHONPATH.

| Suite | Source passes | Installed passes |
|---|---:|---:|
| Phase 1 | 95 | 95 |
| Phase 2 | 48 | 48 |
| Phase 3 | 64 | 64 |
| Phase 4 | 73 | 73 |
| Phase 5 | 58 | 58 |
| Phase 5B (historical) | 62 | 62 |
| Prior closed native fixture | 32 | 32 |
| Consolidated Phase 6 | 28 | 28 |
| **Total** | **460** | **460** |

**920 passing final test executions, zero final failures, zero recorded skips.** This is 460 distinct suite executions per environment, not 920 unique tests. Initial closed-delivery run: 17 passes, 1 failure caused by assigning the wrong test-only failure-injection attribute. Fixed harness, reran all tests. Initial repair run: 8 setup errors caused by fixture initialization without required original Git/source; fixed harness and reran. Initial design validation detected a README link to documentation not yet written; completed documentation and reran. Retained all initial and final logs. No test deleted or waived.

Foundation design validation: 34 schemas; 33 positive and 20 negative fixture checks; 104 positive and 203 negative contract payload checks; 52 tool contracts; 34 skills; six workflow modes; 87 edges; original master digest and golden canonical vector verified; 18 deferred SQLite projection tables; 99 relative links. These are design checks, not runtime/host certification.

Protected-content comparison: 151 prior files byte-identical (including 34 JSON schemas, 103 skill files, catalogs/profiles/templates and master specification). The existing canonical schemas and catalog remain unchanged. New commands are closed local CLI extensions, not new unrestricted model-facing tools. Wheel CRC and all source Python entries checked. Existing regression behavior retained within test coverage.

## 4. Actual installed CLI pilot observations
### Closed synthetic IMPLEMENT (AC-32)
The test harness constructed a fresh disposable Git repository with an original defective function, not a pre-corrected candidate. The installed CLI prepared and confirmed exact scoped plan and trust enrollment, issued signed mutation permit, mediated the source change, performed isolated native verification, accepted a separately signed synthetic review, produced trace and readiness, and completed.

- 39 actual CLI calls, including 17 exact PTY confirmations. Native check outcome **pass**, isolation_verified=true.
- Task terminal state **COMPLETED**, application_verified=true (exact synthetic-only), human_identity_verified=false.
- Completion ref: `fixture-completion-b69af921036f31325498d94e533f6e4c`.
- Accepted changeset ref: `fixture-changeset-4d3e6bdc0a36a204054083ccf8da347e`.
- Native run ref: `fixture-run-95d01afa4b52f8ebbf91b89a5388bffe`.
- Original file SHA-256 `ee5341d92c3e6ea1b418d45f8c57e12e12367b1ec5739a4ef8a7608b64b865a6`, corrected SHA-256 `62ad855e8742a2bb6a8588f61d1fe773922b45ba419b855e7e4d8a7d799706f3`.
- Original retained; Git HEAD and index unchanged; consistent journal; three required trace records.
- Sum of recorded call durations 26.61 seconds, median 0.62 seconds, maximum 1.38 seconds. This is a rehearsal observation, affected by concurrent regression workload, not performance SLA.

### Recovery and backup-format migration
12 actual installed CLI calls; five exact PTY confirmations. Created bounded verified same-root backup, migrated to v2 content-addressed envelope, inspected it, deliberately damaged a nonmanifest record in the disposable journal, repaired active generation with intact original manifests, verified same journal head and preserved damage. Original backup retained. v2 proof: transformed=true, semantic_replay_verified=true, live_activation=false, logical files 9, physical blobs 9, canonical version 1.0.0. Recovery receipt repaired and journal consistent. Sum of recorded durations 3.81s, median 0.31s, max 0.44s. See raw output and JSON summaries in the ZIP.

### Offline install and uninstall
Build: Python 3.12.16, setuptools 84.2.1, wheel 0.48.0; jsonschema 4.26.0, referencing 0.37.0 and cryptography 50.0.0 already present. No index or third-party downloads. The dedicated test venv used system-site-packages specifically for offline availability, not a production isolation recommendation. Uninstall returned 0, package import no longer available and all 211 files in pilot project trees were byte-identical pre/post removal. Uninstall did not remove project metadata or source.

## 5. Architecture and change inventory
New implementation: `src/aserf/domain/fixture_delivery.py` (canonical reducer and signed provenance), `src/aserf/infrastructure/fixture_execution.py` (pending-first effect and atomic exchange), `active_restore.py` (same-head generation repair), `backup_migration.py` (v2 inert backup format). Updated CLI, governance actions/store/replay, verification denial logic, state pending guard, package version and optional dependency declaration. New tests in `tests/phase6/test_delivery.py` and `test_repair.py`. Pilot scripts `scripts/phase6_delivery_pilot.py`, `scripts/phase6_recovery_pilot.py` use installed CLI and synthetic fixture only. New ADRs 044, 045, 046; new Phase 6 usage, release gate and validation docs. README, SECURITY, AGENTS, CHANGELOG and runtime dependency inventory refreshed. Master and normative resources not changed.

Security decisions taken within scope: reuse locally available maintained Ed25519 backend, no bespoke cryptography and no download. Synthetic role enrollment is exact-confirmed but not backed by human identity trust infrastructure. Linux renameat2 exchange used without overwrite fallback. Mutation preserves the displaced source and repair preserves the displaced metadata generation. No Git staging/commit by runtime. V2 migration changes only the backup envelope; no invented target canonical schema. All journals remain append-only except the explicit same-head retained-generation repair of damaged data. No implicit consent, no arbitrary command execution, no paid calls, no provider integration, no external publishing.

## 6. Release gate and limitations
| Gate | Status | Evidence or remaining condition |
|---|---|---|
| AC-32 closed synthetic full delivery | PASS | Exact installed CLI path proved. No general repository acceptance claim. |
| AC-04/05/15/17/26/29/35/36 relevant synthetic negative behavior | PASS within test scope | Plan-only, unsigned/forged or revoked role, missing trace, pending reconciliation, wrong review key and drift covered. Not all combinations and actual user/organizational authorities tested. |
| Native containment/AC-33 | Scoped pass | Prior fixed native runner and negative tests; no general arbitrary build-script or platform containment claim. |
| AC-24 / recovery | Scoped pass | Existing identity checks retained; new same-head active repair, no rollback. Corrupt or missing manifests, ambiguous/mixed generations, hostile filesystem writers, and arbitrary power-loss recovery not assured. |
| Migration | Scoped pass | v1→v2 backup envelope transforms and replays. Canonical schema migration NOT IMPLEMENTED; no approved target canonical contract; §19.8 specifies migration testing in v1.1. |
| Real independent identity | NOT VERIFIED | Real people, trust root, identity verification, separate accounts, secure key lifecycle and organizational approval need actual controlled enrollment. |
| General personal repository pilot | NOT RUN | Master §19.7 requires separately configured PLAN_ONLY and controlled IMPLEMENT test. No such repository separately authorized and arbitrary writer/native runner intentionally not provided. |
| Supported platforms | Restricted | Actual Linux/Python 3.12.16 only. Python >=3.11 target metadata, Windows/macOS not tested. Wheel filename is not a runtime compatibility guarantee. |
| Production and distribution | NO-GO | No production or CCPS use, publication, licensing decision or security certification. |
| Host integrations | NOT RUN | Generic CLI only; Phase 7 adapters not begun. |
| Complete 36-scenario matrix | NOT CERTIFIED | Prior scoped regression plus new exact synthetic cases are not complete product-wide coverage. |

**Decision:** Release 0.6.0 as a private synthetic validation artifact only, not v1.0. Further real-world validation requires a separately authorized personal sandbox, an approved real scope and real authority. Do not reinterpret these gates as successive numbered phases or waive them to claim a release. No production software, real data or private keys accessed or modified.

## 7. Reproduce / inspect
Unzip source to a new independent directory, verify `sha256sum -c MANIFEST.sha256` from the source root, and consult `docs/architecture/PHASE-6-USAGE.md`. Using an approved local environment with existing dependencies, run offline `python -m pip install --no-index --no-deps /path/to/aserf-0.6.0-py3-none-any.whl`. Check `aserf --version` and `aserf doctor --json`. Execute the provided pilot scripts with an installed CLI and brand-new disposable output roots. Do not drive the pilots at existing projects. All raw evidence is in `docs/qa/phase6-evidence/`. Preserve prior versions and backups; do not mix writers. Signed-event replay requires crypto backend.
