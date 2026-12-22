# Phase 4 validation ledger

Date: 2026-12-20. Python 3.12 Linux parent; trusted system /usr/bin/python3.13 synthetic worker, /usr/bin/unshare with namespace support. Preinstalled jsonschema 4.26.0, referencing 0.37.0, setuptools 84.2.1 and wheel 0.48.0; no index/dependency downloads. Source baseline reconstructed from verified saved 0.3.0 ZIP (not lost Phase 3 draft). Actual Python test fixtures use Git CLI to create synthetic repositories; runtime observer reads Git metadata directly.

| Suite | Phase 4 entry | Final source | Installed wheel |
|---|---:|---:|---:|
| Phase 1 | 95 | 95 | 95 |
| Phase 2 | 48 | 48 | 48 |
| Phase 3 | 64 | 64 | 64 |
| Phase 4 | — | 73 | 73 |
| Total | 207 | 280 | 280 |

280 distinct final tests per execution and 560 successful final test executions across source/installed package. 207 additional entry regressions. Test outputs included in QA. Wheel installed in a separate directory; executed from /tmp with installed package on PYTHONPATH. Final source and wheel resources compared byte-for-byte. No public deployment.

## Phase 4 evidence

- Real isolated Linux fixed worker: matching integers pass/exit 0; different integers fail/exit 1; separate namespaces, empty chroot, capability drop, no project data.
- Real governed pass and fail, immutable pending then receipt, state check, evidence inspection, actual PTY exact confirmation, raw and noninteractive execution denial.
- Test-only trusted worker variants enforce 1-second timeout and excessive output cap; no public worker/argv mutation path. Interruption injected into selector harness verifies group kill branch. Missing executable fixture and changed binding no-run. Invalid/ambiguous results cannot pass.
- Git tracked/untracked/local-ignore synthetic files, corruption/unsupported index layout, safe omission of binary and sensitive data, hostile instructions, symlink, path/name-only metadata, scope and cross-task binding. Scoped modification/deletion, unscoped name addition, index and HEAD changes, double observation and commit recheck.
- Crash after pending publication and before receipt publication injected using existing failure hook; pending remains, no automatic relaunch. Stage/lock recovery intentionally not invoked.
- Synthetic pass never satisfies application criteria. Read-only trace and verify.status report required criteria not_run.

Historical intermediate doctor compatibility failure was corrected; all final test suites rerun. No security audit, full acceptance matrix, malicious-host test, general application verification, actual network penetration test, Windows/macOS or other OS/filesystem support run. Scope remains developer fixtures only.
