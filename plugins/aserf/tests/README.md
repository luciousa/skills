# Synthetic validation

Run both suites with approved dependencies available:

```bash
PYTHONPATH=src python -m unittest discover -s tests/phase1 -v
PYTHONPATH=src python -m unittest discover -s tests/phase2 -v
python scripts/validate_foundation.py
```

Phase 1 tests cover the foundation and legacy fixture journal. Phase 2 tests cover the governed local metadata path and negative authorization/replay controls. No real data, actual application edits, provider calls, or deployment. Test-only subprocesses exercise the CLI. See docs/qa/PHASE-2-VALIDATION.md.

Phase 3: `PYTHONPATH=src python -m unittest discover -s tests/phase3 -v`. Tests validate manifest integrity, deterministic selection, scoped instruction observation, context budgeting/omissions, scoped reference memory and legacy/replay/CLI boundaries. See docs/qa/PHASE-3-VALIDATION.md.

Phase 4: `PYTHONPATH=src python -m unittest discover -s tests/phase4 -v`. Real synthetic Git fixtures are prepared using test-harness Git; ASERF observation does not invoke Git. Linux fixed-worker tests use the actual bounded isolated backend when available, otherwise explicitly skip. A PTY test exercises exact local confirmation; crash, timeout, output bound and interrupted fixtures exercise negative receipts.

Phase 5: `PYTHONPATH=src python -m unittest discover -s tests/phase5 -v`. Synthetic checkpoints and handoff, stale authorization and repo/context, explicit recovery under a real terminal confirmation, actual killed writer process, interrupted recovery receipt, backup verification and same-root semantic replay. No real application data or destructive live restore; Linux fixture results only. See docs/qa/PHASE-5-VALIDATION.md.

Phase 5B: PYTHONPATH=src python -m unittest discover -s tests/phase5b -v. Tests exercise the exact planning contract, full synthetic metadata workflow through checkpoint/handoff/fresh context/review/trace/receipt/backup/physical restore, negative review and evidence gates, real synthetic invocation that never meets application criteria, commit-time and prepublication drift, actual terminal confirmation and inert restore corruption/identity/version rejection. No application mutation, full app delivery or live activation.
