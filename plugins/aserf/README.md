# ASERF — Agentic Software Engineering Reliability Framework

**Private alpha 0.6.0 · Phase 6: Governed Synthetic Delivery and Release Validation · 2026-12-20**

Phase 6 consolidates the remaining closed synthetic implementation work: mediated exact source correction, separate owner-enrolled Ed25519 synthetic roles, native checks, signed review, trace, readiness and completion, same-head active journal repair and inert backup-envelope migration. No general application runner, real human identity, historical rollback, canonical schema transformation, production use or v1.0 clearance. See [Phase 6 usage](docs/architecture/PHASE-6-USAGE.md), [Phase 6 release gate](docs/planning/PHASE-6-RELEASE-GATE.md) and [validation](docs/qa/PHASE-6-VALIDATION.md).

ASERF is a provider-independent, local-first framework for engineering reliability. Phase 5B adds deterministic local review/findings, evidence freshness and trace, a separately confirmed closed PLAN_ONLY readiness/final receipt, and private inert physical restore rehearsal with same-schema compatibility check. General application completion and managed independent review remain unavailable. Phase 5 added explicit governed checkpoints, revalidated non-executing resume, reference-only handoffs, non-destructive quarantine of eligible uncommitted state, and private bounded metadata backups with read-only restore preview. Phase 4 added bounded Git metadata/scoped file observation, explicit baseline/diff records and one opt-in isolated synthetic verification command. Phase 3 added a 34-skill declarative registry, bounded data-only context, restrictive instruction diagnostics and reference memory on top of locally confirmed task lifecycle, bounded snapshots/scope, requirements, plan and decision revisions, approval lifecycle and deterministic policy assessment over the Phase 1 journal. **This is a private development build, not the v1.0 runtime product.** Local approval is not organizational identity or permission to mutate an application; general project-code runners, application acceptance evidence guards, full instruction interpretation, semantic memory, host hooks and managed authority remain unavailable.

## Start here

- [Phase 5B scoped completion gate](docs/planning/PHASE-5B-GATE.md)
- [Phase 5B operational guide](docs/architecture/PHASE-5B-USAGE.md)
- [Phase 5B validation ledger](docs/qa/PHASE-5B-VALIDATION.md)
- [Phase 6 conditional handoff](docs/planning/PHASE-6-HANDOFF-v0.5.1.md)

- [Phase 5 completion gate](docs/planning/PHASE-5-GATE.md)
- [Phase 5 operational guide](docs/architecture/PHASE-5-USAGE.md)
- [Phase 5 validation ledger](docs/qa/PHASE-5-VALIDATION.md)
- [Historical Phase 6 conditional handoff](docs/planning/PHASE-6-HANDOFF.md)

- [Phase 4 completion gate](docs/planning/PHASE-4-GATE.md)
- [Phase 4 operational guide](docs/architecture/PHASE-4-USAGE.md)
- [Phase 4 validation ledger](docs/qa/PHASE-4-VALIDATION.md)
- [Historical Phase 5 entry handoff](docs/planning/PHASE-5-HANDOFF.md)

- [Phase 3 gate](docs/planning/PHASE-3-GATE.md)
- [Phase 3 operational guide](docs/architecture/PHASE-3-USAGE.md)
- [Phase 3 validation](docs/qa/PHASE-3-VALIDATION.md)
- [Historical Phase 4 entry handoff](docs/planning/PHASE-4-HANDOFF.md)

- [Phase 2 gate and implementation report](docs/planning/PHASE-2-GATE.md)
- [Phase 2 operational guide](docs/architecture/PHASE-2-USAGE.md)
- [Historical Phase 3 entry handoff](docs/planning/PHASE-3-HANDOFF.md)
- [Phase 2 validation ledger](docs/qa/PHASE-2-VALIDATION.md)
- [Phase 1 gate and implementation report](docs/planning/PHASE-1-GATE.md)
- [Local CLI and operational guide](docs/architecture/PHASE-1-USAGE.md)
- [Historical Phase 2 entry handoff](docs/planning/PHASE-2-HANDOFF.md)
- [Phase 1 test report](docs/qa/PHASE-1-VALIDATION.md)
- [Approved master specification](docs/architecture/ASERF-Master-Architecture-and-Implementation-Specification-v1.0.md)
- [Phase 0 decision report](docs/planning/PHASE-0-GATE.md), [Phase 0 contract guide](docs/architecture/CONTRACTS.md), [ADRs](docs/adr/INDEX.md), [invariants](docs/governance/INVARIANTS.md), [threat model](docs/governance/THREAT-MODEL.md)
- [Versioned schemas](schemas/v1), [catalogs](contracts/v1), [fixtures](fixtures), [backlog](docs/planning/BACKLOG.md)

## Quick start (approved local environment)

Use Python 3.11+ **target**; Python 3.12 on Linux was actually tested. The observed dependency inventory is in requirements-runtime-observed.txt. If dependencies are absent, obtain installation approval through your environment's trusted package process; this package never installs third-party dependencies itself. For a source checkout with approved dependencies installed:

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m aserf doctor --json
python -m aserf project init --root "C:\path\to\synthetic-project" --name "My Test Project" --dry-run --json
```

Bash: `PYTHONPATH=src python -m aserf doctor --json`.

A private local wheel can be installed from an approved local path **with dependencies already available**; use `python -m pip install --no-index --no-deps <local-wheel-path>`. Do not publish. The wheel is a development build, not a support or security certification.

Project initialization defaults to preview. Apply only in a specifically authorized local project using `project init --apply` and the real terminal's exact proposal confirmation. This writes only a new private `.aserf/` metadata directory, not application files or root Git settings. Test in a disposable project first. Project metadata and runtime files are ignored by default using its own `.aserf/.gitignore`.

## Test

```powershell
$env:PYTHONPATH = "src"
python scripts/validate_foundation.py
python -m unittest discover -s tests/phase1 -v
python -m unittest discover -s tests/phase2 -v
python -m unittest discover -s tests/phase3 -v
python -m unittest discover -s tests/phase4 -v
python -m unittest discover -s tests/phase5 -v
python -m unittest discover -s tests/phase5b -v
python -m unittest discover -s tests/phase6b -v
python -m unittest discover -s tests/phase6 -v
```

No pytest installation required. Test suites use synthetic fixture roots, a local schema registry, in-memory SQLite for deferred design DDL only, and controlled Git fixture setup and process tests in the test harness. The runtime has only fixed, explicitly opted-in Linux synthetic checks and one exact mediated synthetic source correction, no general application-code runner. Windows/macOS tests still pending.

## Contract governance and distribution

Phase 0 master and machine-readable contracts preserved; Phase 1 decisions extend the original ADR index. Do not change normative contracts or bypass authorization. No remote repository created, no public license selected. Phase 6 is consolidated into this build; the closed synthetic application path, same-head recovery and backup-envelope transformation are implemented. General application implementation, human identity and canonical-schema transformations remain outside this build. A personal test repository pilot remains conditional on explicit authorization. The master v1.0 gate is not passed. Do not use on enterprise production systems or share sensitive data until authorized organization policy and platform tests exist.
