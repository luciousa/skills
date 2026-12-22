# Phase 2 operational guide — 0.2.0

This private development package is a **metadata-only** local governance engine. Use synthetic projects and approved dependencies; OS identity, organization roles and an OS sandbox are not provided. Do not put secrets, confidential data, student records or raw private transcripts into task text, CLI arguments or state. Commands are examples for Bash with source checkout and existing approved dependencies.

## Setup

```bash
export PYTHONPATH=src
root="$(mktemp -d)"
printf '// synthetic fixture\n' > "$root/Example.cs"
python -m aserf doctor --json
python -m aserf project init --root "$root" --name "Synthetic" --dry-run --json
python -m aserf project init --root "$root" --name "Synthetic" --apply --json
```

Review the actual prompt and type exactly the requested INITIALIZE digest. For each subsequent command use --dry-run first; replace it with --apply only after review, then type the terminal's exact CONFIRM digest. Neither a pasted JSON actor nor a pipe can substitute. Obtain the task ID and latest task_revision from the result after every successful apply, not from a stale example. Every apply is a separate local metadata consent.

## Representative lifecycle

```bash
python -m aserf govern --root "$root" --action task.create --request-id demo-create --args-json '{"title":"Synthetic task","intent":"Plan a synthetic edit","mode":"IMPLEMENT","risk":"R1"}' --dry-run
# Apply, confirm, and set tid to the returned data.task_id.
tid=REPLACE_WITH_ACTUAL_UUID

python -m aserf govern --root "$root" --action task.transition --task-id "$tid" --expected-revision 1 --args-json '{"target_state":"DISCOVERY","reason":"Begin local discovery"}' --dry-run
python -m aserf govern --root "$root" --action scope.set --task-id "$tid" --expected-revision 2 --args-json '{"allowed_paths":["Example.cs"],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state","mutate_application"],"classification_limit":"INTERNAL","instructions_reviewed":true}' --dry-run
python -m aserf govern --root "$root" --action task.transition --task-id "$tid" --expected-revision 3 --args-json '{"target_state":"PLANNING","reason":"Scope established"}' --dry-run
python -m aserf govern --root "$root" --action requirement.upsert --task-id "$tid" --expected-revision 4 --args-json '{"kind":"functional","priority":"P0","statement":"Document the synthetic change","acceptance_criteria":[{"criterion_id":"crit-1","statement":"Planned check must produce evidence","required":true,"evidence_kind":"test"}]}' --dry-run
```

Apply in sequence. Next draft a plan at revision 5; replace REPLACE_REQ with actual data.requirement_ref (not title or criterion).

```bash
python -m aserf govern --root "$root" --action plan.draft --task-id "$tid" --expected-revision 5 --args-json '{"steps":[{"step_id":"step-1","title":"Synthetic edit plan","depends_on":[],"affected_paths":["Example.cs"],"requirement_refs":["REPLACE_REQ"],"verification_ids":["crit-1"]}],"verification_ids":["crit-1"],"rollback":"No application mutation"}' --dry-run
python -m aserf govern --root "$root" --action task.transition --task-id "$tid" --expected-revision 6 --args-json '{"target_state":"AWAITING_APPROVAL","reason":"Plan ready"}' --dry-run
python -m aserf govern --root "$root" --action approval.grant --task-id "$tid" --expected-revision 7 --args-json '{"expires_in_hours":1}' --dry-run
python -m aserf govern --root "$root" --action task.transition --task-id "$tid" --expected-revision 8 --args-json '{"target_state":"APPROVED","reason":"Current local approval"}' --dry-run
python -m aserf govern --root "$root" --action task.transition --task-id "$tid" --expected-revision 9 --args-json '{"target_state":"IMPLEMENTING","reason":"Metadata marker only"}' --dry-run
```

A resulting IMPLEMENTING state is **not permission to edit source or run commands**. VERIFYING remains unavailable. A PLAN_ONLY task may create read/metadata scope, never scope application mutation, and cannot complete without later proof. Other modes may traverse only their permitted supported guards.

## Twelve local actions and fields

| Action | Required args | Extra optional args |
|---|---|---|
| task.create | title, intent, mode, risk | no task ID/revision for create |
| scope.set | allowed_paths, denied_paths, allowed_operations, classification_limit, instructions_reviewed | excluded_systems |
| requirement.upsert | kind, statement, priority, acceptance_criteria | requirement_ref, source_refs |
| plan.draft | steps, verification_ids, rollback | none |
| decision.record | question, alternatives, rationale, selected_option | source_refs, supersedes |
| task.transition | target_state, reason | none |
| approval.grant / approval.deny | expires_in_hours | none |
| approval.revoke | approval_ref, reason | none |
| task.pause | reason, incomplete=true | no checkpoint generated |
| task.cancel | reason | none |
| policy.record | operation, paths, risk, network_required, classification | command_id |

Kinds functional/non-functional/constraint; priorities P0/P1/P2; local data PUBLIC/INTERNAL only. Plan criterion IDs refer to proposed acceptance criteria, not actual checks. Scope captures existing exact files, not glob allow rules or a repository-wide inventory. Deny globs are case-conservative. Supported prospective operations: read_workspace, write_aserf_state, mutate_application, native_verification; the latter two do not become executable. R3 managed approval unavailable; R4 denied.

## Query and assess

```bash
python -m aserf query --root "$root" --tool task.get --task-id "$tid" --json
python -m aserf query --root "$root" --tool risk.assess --task-id "$tid" --args-json '{"operation":"mutate_application","paths":["Example.cs"]}' --json
python -m aserf query --root "$root" --tool policy.evaluate --task-id "$tid" --args-json '{"operation":"mutate_application","paths":["Example.cs"],"risk":"R2","network_required":false,"classification":"INTERNAL"}' --json
python -m aserf state check --root "$root" --json
```

A policy assessment can be structurally successful (exit 0) with decision deny or approval_required; check the decision. It neither executes an action nor grants authority. The transient result is not a journal record; policy.record persists one with local confirmation. Exit codes: 2 invalid, 3 denied, 4 approval required, 5 conflict/stale, 6 unavailable, 8 integrity failure. Raw write requests remain blocked. Retry an identical committed intent with the exact same request ID, fields/revision and confirmation; no duplicate commit. If any payload changes, use a new request ID and current revision after review. An unresolved lock or stage is a blocker, not an invitation to delete it.

## Boundaries

No automated instruction resolver, detached signature, role/identity verification, Git invocation, completion or checkpoint resume. Current bounded observations hash bytes with limits and detect change but do not guarantee containment against a hostile concurrent OS actor. Local state is plaintext metadata; no organizational approval or encryption at rest supplied. Linux tests are not Windows certification. Never upgrade or migrate consumer state without backup, authorization and a tested rollback strategy. Phase 1 journals can be read as an unchanged prefix; older writers must not be used once governed commits exist.
