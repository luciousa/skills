# Phase 6B.1 validation ledger — 0.6.0a1 (2026-12-20)
Scope: exact synthetic fixture native application verification and closed one-file assessment; not full Phase 6B or AC-32 acceptance.

## Baseline and integrity
Original Phase 5B source and wheel and Phase 6A evidence/assessment checksums verified against earlier reported hashes. Original source manifest passed. Normative master, 34 schema JSON files, 7 contract catalog files and 103 skill files preserved byte-for-byte. Foundation design validator passed, explicit caveat: planned 36 acceptance scenarios are not run by that validator. New ADR-043. No schema transformation. No application/data/production repo or provider/network dependency.
 
## Regression
| Suite | Source | Installed wheel |
|---|---:|---:|
| Phase 1 | 95 | 95 |
| Phase 2 | 48 | 48 |
| Phase 3 | 64 | 64 |
| Phase 4 | 73 | 73 |
| Phase 5 | 58 | 58 |
| Phase 5B | 62 | 62 |
| Phase 6B.1 | 32 | 32 |
| Total | 432 | 432 |

All 14 suite exit codes zero; 864 executions (432 unique collection repeated), no skipped tests in final runs. Source/wheel suites ran concurrently; not a benchmark. Phase 6B initial test run preserved: 30/31 passed; corruption injection failed because Git's loose object was read-only. Corrected fixture setup to chmod the known synthetic object before corrupting it; did not weaken product guard. Added receipt-mode drift test, 32/32 final.

Package built offline using already installed setuptools/wheel, dependencies available in system-site-packages venv; no downloads. Installed package resolved inside disposable venv; all 183 aserf package payload entries match source/resource and wheel bytes. Read-only replay of six previous Phase 6A journals succeeded with new installed runtime. Old 0.5.1 rejected new-policy root (exit 6). No mixed-version writing.

## Actual CLI pilot
Two distinct fresh synthetic repos through installed entrypoint with exact previews and test-driver PTY input. First attempt blocked before initialization due ambiguous parent traversal in the driver path (exit 3); no product relaxation. Preserve original logs, driver and dry-run diagnostic. Normalize output root in driver, repeat on entirely new roots. Original defective function actual four assertions fail (exit 9), corrected actual four pass (exit 0); namespace/empty chroot/capability drop verified by fixed runner. Both source bytes, staged index bytes, HEAD preserved; exact current closed fixture provenance current following check; mode change by harness makes receipt stale. Not arbitrary application criterion (verify.status not_run), no application completion. Simulated exact confirmation is not independently authenticated human action.

## Limits
Only known fixture bytes; no general app scope, mediated app mutation or app delivery trace/completion. No independent human authority, active restore, schema transform, real model/adapter/enterprise, Windows/macOS or release certification. Phase 6B and AC-32 remain incomplete. Evidence/ logs in phase6b-evidence. Read usage and remaining design before any further increment.
