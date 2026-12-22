# Phase 6 validation ledger — 2026-12-20, private alpha 0.6.0

Test environment: Linux, CPython 3.12.16, local Git fixture repositories; cryptography 50.0.0, jsonschema 4.26.0 and referencing 0.37.0 already installed. Wheel built and installed without index or dependency acquisition in disposable system-site-packages venv.

| Suite | Source | Installed wheel |
|---|---:|---:|
| Existing Phase 1 | 95 pass | 95 pass |
| Existing Phase 2 | 48 pass | 48 pass |
| Existing Phase 3 | 64 pass | 64 pass |
| Existing Phase 4 | 73 pass | 73 pass |
| Existing Phase 5 | 58 pass | 58 pass |
| Existing Phase 5B | 62 pass | 62 pass |
| Prior native fixture tests | 32 pass | 32 pass |
| Consolidated Phase 6 | 28 pass | 28 pass |
| **Total** | **460 pass** | **460 pass** |

The 28 added cases consist of 18 closed delivery tests and 10 active repair / backup migration tests. All 920 final test executions passed. Initial delivery test run had 1 failure (injection assigned wrong test hook; corrected); initial active repair test run had 8 setup errors (synthetic project fixture missing Git/original source; corrected); exact initial logs retained. No test disabled or waived. Evidence in phase6-evidence. Test count is not a claim of complete master acceptance coverage.

Installed CLI pilot: 39 actual calls, using disposable fixture, preview and PTY exact-confirmation, original defective function changed to corrected multiplication, native check passes, separate ephemeral signing keys and no private key storage, three trace records, completed; Git HEAD and index unchanged, original retained. Review key proves possession, not human authentication. Installed recovery pilot: 12 calls, verified backup, actual v1-to-v2 envelope transformation, deliberately corrupted disposable journal payload, repaired active same-head generation, damaged bytes retained, verified journal. Manifest and receipt digests recorded in summary JSON. Raw CLI log includes synthetic public keys/signatures and synthetic project IDs, never private keys or real data. Test status recorded at execution, not a present authority statement.

Baseline comparison: 151 protected files unchanged, including 34 JSON schemas, 103 skill files and the master specification. Wheel 44 Python source files byte-identical. Release gate remains NO-GO outside the closed synthetic scope. See [release gate](../planning/PHASE-6-RELEASE-GATE.md).

Foundation validation passed after adding the referenced release documents: 34 schemas, 33 positive / 20 negative fixtures, 104 positive / 203 negative tool-payload checks, 52 contracts, 34 skills, six modes, 87 workflow edges, 18 deferred SQLite tables, master/digest golden vector and 99 relative Markdown links. This design validation is not runtime certification. Initial invocation found the not-yet-created gate documentation; rerun passed. Wheel uninstall in the dedicated virtual environment returned success, ASERF import was absent afterward, and all 211 files in the two disposable fixture projects were byte-identical before and after uninstall. Pilot timing observations (not a benchmark/SLA): delivery 26.61s sum of 39 CLI calls (median 0.62s, max 1.38s); recovery 3.81s for 12 calls (median 0.31s, max 0.44s); 17 and 5 exact local confirmations respectively.
