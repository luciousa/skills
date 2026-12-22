# Phase 5B operational guide — v0.5.1 private alpha

Use a disposable local synthetic conventional Git fixture. Existing project instructions, metadata authorization and Phase 4/5 limits apply; no mixed-version writers. ROOT, TASK, REV and refs below are actual current values. Every mutation is previewed and separately applied with exact local interactive confirmation. Use the just-returned task revision. No application writes or arbitrary native code.

## 1. Planning contract

~~~bash
aserf inspect --root "$ROOT" --kind delivery-contract
~~~

Create PLAN_ONLY task, transition to DISCOVERY, scope tracked fixture.txt to INTERNAL with exactly read_workspace/write_aserf_state, transition PLANNING. The only eligible objective deliverable is one constraint requirement with exactly three required planning predicates and fixed statements. This prevents arbitrary text being silently passed. Use this requirement.upsert JSON:

~~~json
{
  "kind": "constraint",
  "statement": "Produce a scoped planning deliverable with validated plan coverage and unchanged observed scoped files.",
  "priority": "P0",
  "acceptance_criteria": [
    {"criterion_id":"criterion-plan","statement":"Current proposed plan covers every current requirement and required planning criterion.","required":true,"evidence_kind":"plan-coverage-v1"},
    {"criterion_id":"criterion-scope","statement":"Observed scoped tracked file bytes and bounded repository metadata match the locally confirmed observation baseline.","required":true,"evidence_kind":"scoped-baseline-v1"},
    {"criterion_id":"criterion-review","statement":"Current local advisory review exists with no open medium, high or blocker findings.","required":true,"evidence_kind":"local-review-v1"}
  ]
}
~~~

Draft plan with every criterion and requirement linked to scoped paths and valid steps. Plan validation checks coverage/dependency structure, not semantic quality of application plans. If resumed after checkpoint, capture fresh context with current scope, plan and requirements included/current, using e.g. context.capture args:

~~~json
{"skill_refs":["requirements-analysis"],"source_refs":["scope-REPLACE","req-REPLACE","plan-REPLACE"],"max_bytes":24000,"classification":"INTERNAL"}
~~~

## 2. Review

~~~bash
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action repo.capture --args-json '{}' --dry-run
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action repo.diff --args-json '{"baseline_ref":"repo-snapshot-REPLACE"}' --dry-run
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action review.record --args-json '{"changeset_ref":"changeset-REPLACE","findings":[]}' --dry-run
aserf inspect --root "$ROOT" --task-id "$TASK" --kind review --args-json '{"review_ref":"review-REPLACE"}'
~~~

Use snapshot returned from capture and changeset from diff. Phase 4 no-change diff remains scope_status unknown; only bounded metadata and scoped tracked bytes verified for planning. No complete worktree pass. Current local advisory review (independence unverified) is not approval or independent human review. Explicit local finding input example:

~~~json
{"changeset_ref":"changeset-REPLACE","findings":[{"severity":"high","statement":"Synthetic missing planning decision","requirement_refs":["req-REPLACE"],"evidence_refs":[]}]}
~~~

Open medium/high/blocker findings prevent completion despite later clean review. Only older automatic finding can resolve if newer current advisory review demonstrates objective blockers gone:

~~~bash
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action finding.resolve --args-json '{"finding_ref":"automatic-finding-REPLACE","review_ref":"review-REPLACE"}' --dry-run
~~~

Manual findings cannot be closed or accepted by unverified assertions.

## 3. Trace and evidence

Repeat trace.record for each actual current criterion. Use current review ref. The matrix exposes every matching step and recorded/effective outcome; synthetic current provenance is not application evidence.

~~~bash
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action trace.record --args-json '{"criterion_ref":"criterion-plan","review_ref":"review-REPLACE"}' --dry-run
aserf inspect --root "$ROOT" --task-id "$TASK" --kind delivery-trace --args-json '{"review_ref":"review-REPLACE"}'
aserf query --root "$ROOT" --task-id "$TASK" --tool evidence.validate --args-json '{"evidence_refs":["review-evidence-REPLACE"],"snapshot_ref":"repo-snapshot-REPLACE"}' --json
~~~

Delivery uses a 24-hour freshness window for supported evidence, review and trace. Valid means current provenance, not a claim of pass. Stale/unknown/absent trace or custom/app criterion blocks. Changed state or later review requires re-review/re-trace.

## 4. Readiness and final receipt

~~~bash
aserf inspect --root "$ROOT" --task-id "$TASK" --kind completion-gates --args-json '{"review_ref":"review-REPLACE","final":false}'
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action completion.prepare --args-json '{"review_ref":"review-REPLACE"}' --dry-run
aserf inspect --root "$ROOT" --task-id "$TASK" --kind completion-gates --args-json '{"review_ref":"review-REPLACE","final":true}'
aserf govern --root "$ROOT" --task-id "$TASK" --expected-revision "$REV" --action completion.finalize --args-json '{"review_ref":"review-REPLACE"}' --dry-run
aserf inspect --root "$ROOT" --task-id "$TASK" --kind completion --args-json '{"ref":"completion-REPLACE"}'
~~~

Only exact closed PLAN_ONLY deliverable passes. Successful prepare enters READY_TO_COMPLETE, finalize requires exact latest readiness revision and binding. Blocked apply records normative blocked completion, preserves state and returns exit 3. Never bypass through ordinary task.transition. A stale READY task is not reopened: pause/cancel and separately plan new task if needed. Completed receipt historical and immutable, not present-day repo certification. All app verification and independent reviewer gates unavailable.

## 5. Physical inert fixture restore

Explicit generic new synthetic opt-in (project init --enable-synthetic-verification) required. Make validated backup using Phase 5. Fresh lowercase restore slot prefixed restore-.

~~~bash
aserf state backup --root "$ROOT" --ref backup-after-delivery --dry-run
aserf state restore-fixture --root "$ROOT" --ref backup-after-delivery --target restore-exercise --dry-run
aserf state restore-inspect --root "$ROOT" --target restore-exercise
aserf state migration-check --root "$ROOT" --ref backup-after-delivery --target-version 1.0.0
~~~

Use --apply for backup and restore-fixture after exact confirmation. Physical copy/receipt under .aserf/runtime/restores/restore-exercise. No live journal replacement, arbitrary path, overwrite, app data, transformation or cleanup. Partial/tampered targets retained, inspection rejects. Same-schema compatibility checks replay; other versions denied. Original plaintext metadata may be copied; heuristic scanning is not encryption or DLP. Synthetic-only private use. Unverifiable active journal remains untouched.

See Phase 5B gate and QA ledger; Phase 6 requires owner authorization and unresolved prerequisite closeout.
