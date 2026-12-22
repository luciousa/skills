# Phase 1 engineering checkpoint and change ledger

Date: 2026-12-20. Development version 0.1.0. Phase 1 scoped implementation complete; actual Windows/macOS verification pending. No Phase 2 authorization.

- Phase 0 baseline: `31974e507d9c89fda08d1891e8efda7d69401dcb`.
- Phase 1 implementation commit: `73a066eb3cb32651e920293f38904240c09ff316`.
- A subsequent local package-seal commit adds this checkpoint and refreshed integrity manifest. No remote repository.
- Approved master/schema/catalog files unchanged. Tests: 95 source, 95 installed wheel; Phase 0 validator passed. No pending process invocations in ASERF runtime (runner does not exist).
- Permitted next action: owner review and separately authorize Phase 2 after the proposed handoff. See PHASE-1-GATE.md, PHASE-2-HANDOFF.md and QA report.

## Exact tracked changed paths in the implementation commit

```text
M	.gitignore
M	AGENTS.md
M	CHANGELOG.md
A	MANIFEST.in
M	README.md
A	docs/adr/ADR-019.md
A	docs/adr/ADR-020.md
A	docs/adr/ADR-021.md
A	docs/adr/ADR-022.md
M	docs/adr/INDEX.md
A	docs/architecture/PHASE-1-USAGE.md
A	docs/planning/PHASE-1-GATE.md
A	docs/planning/PHASE-2-HANDOFF.md
A	docs/qa/PHASE-0-MANIFEST.sha256
A	docs/qa/PHASE-1-DESIGN-RECHECK.txt
A	docs/qa/PHASE-1-INSTALLED-WHEEL-TESTS.txt
A	docs/qa/PHASE-1-UNIT-TESTS.txt
A	docs/qa/PHASE-1-VALIDATION.md
A	pyproject.toml
A	requirements-runtime-observed.txt
M	scripts/validate_foundation.py
A	setup.py
M	src/aserf/README.md
A	src/aserf/__init__.py
A	src/aserf/__main__.py
A	src/aserf/application/__init__.py
A	src/aserf/application/project.py
A	src/aserf/application/service.py
A	src/aserf/cli.py
A	src/aserf/domain/__init__.py
A	src/aserf/domain/errors.py
A	src/aserf/domain/jsoncodec.py
A	src/aserf/domain/models.py
A	src/aserf/infrastructure/__init__.py
A	src/aserf/infrastructure/filesystem.py
A	src/aserf/infrastructure/resources.py
A	src/aserf/infrastructure/state.py
A	src/aserf/ports/__init__.py
A	src/aserf/ports/clock.py
A	src/aserf/ports/filesystem.py
A	src/aserf/ports/state.py
A	tests/phase1/helpers.py
A	tests/phase1/test_cli.py
A	tests/phase1/test_contracts.py
A	tests/phase1/test_project.py
A	tests/phase1/test_state.py
```

Package-seal additions: docs/planning/PHASE-1-CHECKPOINT.md and updated MANIFEST.sha256. Build/cache outputs are excluded.
