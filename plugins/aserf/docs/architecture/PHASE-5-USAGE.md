# Phase 5 operational guide — v0.5.0 private alpha

Use only an authorized disposable local Git fixture with synthetic data. Existing Phase 1–4 journal and contract formats are retained. The Phase 4 generic opt-in runner is unchanged. Stop older ASERF processes before using this version. See Phase 2–4 usage for task creation, scope, approvals and baseline observations.

## 1. Checkpoint and explicit pause

Set ROOT, TASK, REV to your actual synthetic registered project and current revision. Preview first; repeat with `--apply` only after review. The CLI prompts for exactly the displayed digest. Use the revision and refs returned by each committed operation.

```bash
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action checkpoint.create --args-json '{"suspend":true,"reason_code":"interruption"}' --dry-run
aserf inspect --root "$ROOT" --task-id "$TASK" --kind checkpoint --args-json '{"ref":"checkpoint-REPLACE"}'
aserf query --root "$ROOT" --task-id "$TASK" --tool checkpoint.validate --args-json '{"checkpoint_ref":"checkpoint-REPLACE"}' --json
```

Use suspend=false for a non-pausing checkpoint; that checkpoint is not resumable. Reason codes: manual, interruption, context-switch, planned-pause. Runtime observes scope, repository and instructions; it never claims complete source coverage. Inspect displays the structured manifest and a reason-code eligibility report. Missing scope, policy mismatch, repository omissions, instruction conflicts, task revision drift, checkpoint expiry, stale approval and pending invocations are blockers. An eligible report is advisory only.

## 2. Handoff and resume

```bash
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action handoff.create --args-json '{"checkpoint_ref":"checkpoint-REPLACE","classification":"INTERNAL","max_bytes":16384}' --dry-run
aserf inspect --root "$ROOT" --task-id "$TASK" --kind handoff --args-json '{"ref":"handoff-REPLACE"}'
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action task.resume --args-json '{"checkpoint_ref":"checkpoint-REPLACE","target_state":"DISCOVERY"}' --dry-run
```

After handoff apply, use the **new** checkpoint ref and task revision; the prior checkpoint is superseded. Only the exact recorded safe origin (DISCOVERY, PLANNING, AWAITING_APPROVAL, APPROVED) and available G11 edge are supported. Resume performs no application work and confers no new authority. Recompile fresh context using Phase 3, then reassess approval and plan before any further explicitly approved action. Expired context/memory or changed repository/authority forces re-evaluation, not silent resume. Never infer completed criteria from a handoff. Historical packets are reference-only.

## 3. Local recovery

```bash
aserf recover --root "$ROOT" --kind inspect
aserf recover --root "$ROOT" --kind stage --ref ACTUAL_STAGE_TOKEN --dry-run
aserf recover --root "$ROOT" --kind lock --ref write.lock --dry-run
aserf recover --root "$ROOT" --kind reconcile --ref ACTUAL_RECOVERY_REF --dry-run
aserf state check --root "$ROOT" --json
```

Review each preview; repeat the chosen command with --apply and exact interactive confirmation. Never fabricate refs. Eligible stale stage bytes or dead Linux writer-lock bytes move into private .aserf/runtime/recovery/RECOVERY_REF/quarantine. Intent and receipt retain manifest digests. If interrupted after intent or move, inspect and reconcile explicitly; changed bytes, ambiguous presence or changed head block. A live/reused/legacy/foreign PID is not proof of death. A crashed recovery guard requires operator investigation; do not force remove it. Unknown journal corruption is not repaired. Pending native invocation remains unresolved until the separately confirmed Phase 4 abandon path records unknown; never relaunch automatically.

## 4. Private backup

```bash
aserf state backup --root "$ROOT" --ref backup-before-change --dry-run
aserf state backup --root "$ROOT" --ref backup-before-change --apply
aserf state restore-preview --root "$ROOT" --ref backup-before-change
```

Backup copies only approved bootstrap and committed journal metadata; no source, raw logs, stages, locks or other backups. No pending invocation, stage or competing writer. Manifest last; verify tree, canonical byte digests, identity and semantic replay. A backup ref is a short lowercase slug prefixed backup-. Existing or partial destinations cannot be overwritten. Restore preview never writes or merges active state; different-head or active-journal-unverifiable is diagnostic, not a restore. No live migration, remote export or encryption. Backups may contain original metadata; private synthetic-only use. Do not share .aserf runtime or use real sensitive data.

## Limits

Local private alpha; Linux validated only, no full-app native runner, no actual completion-evidence authority, no rollback or migration, no production use. Review/completion gates and pilot entry remain conditional.
