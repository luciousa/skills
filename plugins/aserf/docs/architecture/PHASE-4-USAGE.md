# Phase 4 operational guide — bounded repository and isolated synthetic checks

Use a disposable local Git repository with only synthetic data. A conventional .git directory and SHA-1 index v2 are required; no linked worktrees, submodules, arbitrary Git configuration or provider access. Existing projects remain default deny for commands. Do not edit policy/marker files manually. The following examples use Bash placeholders; obtain real task, revision, snapshot and plan references from receipts.

## Repository observation
Initialize normally using Phase 1 usage; create a task and scope exact existing readable files with INTERNAL classification and read_workspace and write_aserf_state operations for capture using Phase 2 usage (read-only observation may use read_workspace alone; R3/R4 are denied). Resolve any AGENTS.md warnings before Phase 4. Read-only inspection:
```bash
aserf inspect --root "$ROOT" --task-id "$TASK" --kind repository
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action repo.capture --args-json '{}' --dry-run
```
To persist the baseline, rerun with --apply in a real terminal, review the exact displayed proposal and type the confirmation. Save snapshot_ref and new task revision. Observe drift without writing:
```bash
aserf inspect --root "$ROOT" --task-id "$TASK" --kind repository-diff --args-json '{"baseline_ref":"repo-snapshot-REPLACE"}'
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action repo.diff --args-json '{"baseline_ref":"repo-snapshot-REPLACE"}' --dry-run
```
Persist an observed changeset only through --apply. A changed digest or observed changes block the report; unchanged bounded result is unknown (not full pass). The scan never hashes unscoped file bytes. Ignore classification is only a conservative local literal subset; no full Git status/rename/ignore semantics. No Git operations are executed by the runtime.

## Synthetic native verification
For a **new** disposable generic-only project (not an existing registered project), preview and then explicitly authorize the synthetic-only policy:
```bash
aserf project init --root "$ROOT" --name "Synthetic verification fixture" --profile generic --enable-synthetic-verification --dry-run
aserf project init --root "$ROOT" --name "Synthetic verification fixture" --profile generic --enable-synthetic-verification --apply
aserf inspect --root "$ROOT" --kind commands
aserf query --root "$ROOT" --tool command.list --args-json '{"profile_ids":["generic"],"mode":"IMPLEMENT","risk":"R2"}' --json
```
Preview/apply requires exact local confirmation; do not initialize over existing metadata. Set an IMPLEMENT task and scope read_workspace, write_aserf_state and native_verification with INTERNAL classification and only existing tracked synthetic files. Follow Phase 2 plan draft and local plan approval to reach APPROVED (or IMPLEMENTING). Capture a fresh Phase 4 repository baseline; record its snapshot_ref. Then:
```bash
aserf verify --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --args-json '{"command_id":"synthetic.equal","args":{"left":7,"right":7},"timeout_seconds":5,"baseline_ref":"repo-snapshot-REPLACE"}' --dry-run
```
Review the pending proposal and use --apply with exact TTY confirmation to perform one synthetic attempt. A unique explicit --request-id is recommended. The same request cannot automatically relaunch. The command compares only the two bounded integers in an empty root, NOT application files, builds, tests or business logic. For a synthetic failing case use different integers in a new confirmed attempt. No shell strings, file paths, external code, credentials or network. If the isolation backend is not available, no fallback is used. Result can be pass, fail, not_run or unknown; only actual matching isolated worker result is pass/fail.

## Evidence and trace
```bash
aserf inspect --root "$ROOT" --task-id "$TASK" --kind invocation --args-json '{"ref":"invocation-REPLACE"}'
aserf query --root "$ROOT" --task-id "$TASK" --tool verify.status --args-json '{"plan_ref":"plan-REPLACE"}' --json
aserf inspect --root "$ROOT" --task-id "$TASK" --kind verification-trace --args-json '{"plan_ref":"plan-REPLACE"}'
aserf state check --root "$ROOT" --json
```
Synthetic receipt evidence is provenance of the fixture only. The trace never maps it to application acceptance criteria. All planned criteria remain not_run; workflow verification/completion guards remain blocked.
 
## Interrupted attempts
Inspect the pending invocation and state, never relaunch automatically. If a pending invocation can be explicitly classified as uncertain, and no unresolved staging/lock blocks metadata, preview then confirm abandonment:
```bash
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action verification.abandon --args-json '{"invocation_ref":"invocation-REPLACE"}' --dry-run
```
Abandon records unknown, never proof of non-execution. Do not remove locks/stages or run destructive commands to recover; Phase 5 governs recovery. The legacy general native policy assessment still denies any general process. The synthetic-specific confirmation and policy gates are distinct and restrictive.
