# Phase 5 validation and trace ledger — 2026-12-20

## Observed evidence

Phase 4 archive verified at SHA256 c6756bbb9c0f9f976b2b267de308bb3f289f1d930a27e9d6f024072c96bb6255 and against its internal manifest. Entry source and independently installed Phase 4 wheel all 280 tests passed each. Phase 5 final suites, Linux/Python 3.12:

| Suite | Source | Independently installed wheel |
|---|---:|---:|
| Phase 1 | 95/95 | 95/95 |
| Phase 2 | 48/48 | 48/48 |
| Phase 3 | 64/64 | 64/64 |
| Phase 4 | 73/73 | 73/73 |
| Phase 5 | 58/58 | 58/58 |
| Total | 338/338 | 338/338 |

No failures or skips in final suites. The same 338 tests ran twice (676 passing executions), not 676 unique test cases. Wheel was built offline with existing dependencies, installed with --no-index --no-deps into a separate target, tested from /tmp against that installed package with absolute test paths. Source tests use source package. Test-harness Git and child process operations operate exclusively on disposable synthetic roots. Phase 5 suite tested an actual dead writer (child exits leaving lock), actual PTY exact confirmation on recovery, noninteractive rejection, clock-advanced checkpoint/approval/memory/context expiry, pending invocation refusal, drift, idempotency, tamper and foreign backup rejection. Two simulated failure-hook interruptions exercised recovery intent and move, and incomplete backup manifest. No external API/model, consumer repo, or application database used.

## Scoped requirement evidence

| Normative requirement / AC | Actual disposition |
|---|---|
| FR-026 / AC-19 | Scoped: exact checkpoint manifest and eligibility on unchanged fixture; explicit task resume; fresh context required, not transcript replay |
| FR-027 | Scoped: INTERNAL bounded reference-only handoff, artifact bytes and digest |
| FR-028 / AC-20 | Scoped: repository HEAD/index/scoped source, instructions, task revision, expired approvals and memory/context revalidation; full out-of-scope byte inventory not observed, changed policy must fail registered identity check |
| FR-033 / AC-24 | Partial: private bounded backup, identity/tree/semantic replay, foreign project denied; live restore/migration not implemented |
| FR-036 | Partial: explicit checkpoint and context recompilation guidance, local interruption; actual model/host context switch not tested |
| NFR-019 / AC-17 / AC-18 | Scoped: pending invocation blocks resume, previous immutable state preserved, explicit recovery and simulated interrupted intent/move, actual dead writer; actual power-loss/FUSE guarantees not tested |
| AC-21 | Partial: scoped secret fixture omitted and suspicious metadata backup denied; no general DLP guarantee |
| AC-32 / AC-36 | Not fully covered: app acceptance, independent review and completion gates still unavailable; scoped drift blocks resume, synthetic runs never satisfy app criteria |

The full 36 master acceptance scenarios are not certified. Phase 5 itself does not authorize review/completion, live restore, production access, external export or Phase 6. No actual OS crash/power loss, cross-platform validation, multi-host recovery, encrypted backup, mixed version concurrency or performance benchmark. Journal hash chains are not protection against a privileged attacker rewriting a whole local store. Secret-pattern checks are heuristics only. Backup and quarantine can preserve plaintext metadata; private synthetic-only use.

## Reproduction

```bash
python scripts/validate_foundation.py
for n in 1 2 3 4 5; do PYTHONPATH=src python -m unittest discover -s tests/phase$n -v; done
PIP_NO_INDEX=1 python -m pip wheel --no-index --no-deps --no-build-isolation --no-cache-dir --wheel-dir /approved/output .
```

Raw logs in this directory: PHASE-5-ENTRY-P1…P4, PHASE-5-ENTRY-WHEEL-P1…P4, PHASE-5-SOURCE-P1…P5, PHASE-5-WHEEL-P1…P5, PHASE-5-BUILD, PHASE-5-DESIGN-RECHECK. These are synthetic test outputs, not evidence of application correctness.
