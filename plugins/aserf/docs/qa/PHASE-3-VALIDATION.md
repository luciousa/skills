# Phase 3 validation ledger

Date: 2026-12-20. Reconstructed local private release. Python 3.12.16 Linux; jsonschema 4.26.0, referencing 0.37.0, setuptools 84.2.1, wheel 0.48.0; preinstalled dependencies, no package-index downloads.

| Check | Result |
|---|---:|
| Entry Phase 1 | 95 passed |
| Entry Phase 2 | 48 passed |
| Final source Phase 1 | 95 passed |
| Final source Phase 2 | 48 passed |
| Final source Phase 3 | 64 passed |
| Installed wheel Phase 1 | 95 passed |
| Installed wheel Phase 2 | 48 passed |
| Installed wheel Phase 3 | 64 passed |

207 distinct tests per final test execution; 414 successful final executions across source and installed wheel, not 414 distinct tests. The 143 entry regressions are additionally recorded. Wheel installed in separate target; tests run outside checkout using installed package on PYTHONPATH. All suites use synthetic data. Raw output logs accompany this ledger. Phase 3 covers manifest and graph rejection, version/mode/unknown capabilities, pin retention; restrictive instruction diagnostics, data classification, sensitive/injection omissions, budget and precedence, scope freshness, scoped memory admission, expiry/staleness/forgetting, tamper/replay and CLI admission. Review exact tests in tests/phase3/test_phase3.py.

Phase 0 schemas/catalogs/master unchanged; foundation design validation rerun after documentation. Wheel resources compared byte-for-byte with normative JSON and skill bundles. Release manifest verifies archived tracked files. No Windows/macOS, real model, deployed adapter, external service, live system, security audit, native runner or full normative acceptance matrix run. See Phase 3 gate.
