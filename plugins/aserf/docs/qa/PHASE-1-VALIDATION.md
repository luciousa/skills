# Phase 1 verification report — scoped foundation

Date: 2026-12-20. Scope: synthetic local infrastructure tests, not v1.0 product certification.

## Observed environment

Linux x86_64, Python 3.12.16, local tmpfs workspace; jsonschema 4.26.0, referencing 0.37.0, setuptools 84.2.1, wheel 0.48.0. SQLite 3.55.0 used solely to revalidate deferred Phase 0 schema in memory. No new third-party dependency installed. pytest/mypy/ruff/build unavailable; standard unittest selected. Python 3.11+ is target, not fully tested OS/runtime matrix.

## Executed checks

| Check | Result | Evidence |
|---|---|---|
| Phase 0 design validator | PASS, baseline schemas/catalogs preserved | 34 schemas, 53 record shape fixtures, 307 tool shape checks, six workflow modes, 87 edges, 18 original ADRs, master exact SHA |
| Source unit/contract/integration tests | PASS, 95 tests | [actual verbose tests](PHASE-1-UNIT-TESTS.txt) |
| Package build | PASS | pip wheel --no-index --no-deps --no-build-isolation --no-cache-dir |
| Separate local target wheel install | PASS | pip install --no-index --no-deps to temporary target; dependencies already present |
| Wheel contents | PASS | ZIP integrity + exact source Python files and all 34 schemas / seven catalog JSON byte comparisons |
| Installed-wheel unit/contract/integration tests | PASS, 95 tests | [actual verbose installed tests](PHASE-1-INSTALLED-WHEEL-TESTS.txt); import verified from installed target outside source |
| Linux terminal apply fixture | PASS | Synthetic PTY confirmation, initialization receipt; noninteractive and JSON apply denied |
| Interrupted transaction | PASS on tested local filesystem | Simulated prepublication failures and postpublication error/replay; actual child os._exit before publish leaving pending stage/lock, prior revision unchanged |
| Concurrency | PASS | Controlled cooperating writer lock contention; same request replay and mismatched content/revision conflicts |
| Path/root isolation | PASS on Linux, partial cross-platform coverage | lexical path escapes, case aliases, symlink and hard-link fixture, copied state, existing config conflict |
| OS/host support matrix | PARTIAL | Linux tested only; Windows junction/NTFS case and locking behavior, macOS and network FS not tested |

The offline core is verified using installed dependencies, no-index build/install and mocked network/process functions for capability and schema registry tests. No air-gapped workstation, OS-level network isolation or arbitrary untrusted project code tested. No product-native subprocess runner exists. Test harness launches only synthetic Python subprocesses, including an abrupt exit and PTY fixture.

## Phase 1 acceptance coverage

| Master AC | Phase 1 disposition | Evidence / residual |
|---|---|---|
| AC-01 | scoped PASS | Different registered roots, rejected copied root state/cross-project draft; memory retrieval deferred |
| AC-02 | PASS for foundation | Identical initialization idempotent; conflicting/incomplete .aserf preserved |
| AC-03 | PASS for foundation | Strict JSON and schema/version/format rejections, catalog validation |
| AC-07 | PARTIAL | Linux lexical and actual symlink/hard-link/path fixtures pass; actual Windows/macOS and OS containment not proven |
| AC-18 | scoped PASS | Process interruption and staging/publication/manifest tests on tmpfs; no hardware power-loss guarantee |
| AC-25 | PARTIAL | Local no-index/offline registry/no native provider tests; full offline workflow does not exist |
| AC-29 | PASS for foundation | exact payload replay, changed payload/correlation conflict, revision and lock contention |

The remaining 29 of the master 36 scenarios are NOT RUN as end-to-end acceptance scenarios. Some fixture-level negative checks overlap later ACs (e.g. raw initialization claim ignored), not sufficient to mark them passed. The requirements register is the Phase 0 planning baseline, not a runtime status ledger. Full workflow/approval, process verification, skill/profile/host execution, retention policies, backup/migrations and release gates remain later work.

## Residual limitations

- Local OS user can modify files and recompute chains; digest ledger is not signature or tamper-proof store.
- Path checks are conservative and do not eliminate path race or sandbox bypass; use trusted local filesystem and external OS controls for untrusted project access. No automatic network mount detection.
- Real platform power loss, NTFS locking/junctions, Windows/macOS and Python 3.11 matrix not tested. tmpfs fixture result does not certify durable disk power-loss behavior.
- Actual local TTY confirmation is limited session consent, not unforgeable authority. Synthetic PTY test validates prompt mechanics only.
- Incomplete bootstrap/pending stages/stale lock need explicitly reviewed manual recovery; no automated destructive cleanup.
- No third-party dependency supply-chain security audit or license selection. Observed version list is not platform-wide hash lock.
- All data synthetic. No real consumer repo, host, model, production system, cloud, or live DB accessed.
