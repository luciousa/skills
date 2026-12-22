# Phase 3 operational guide (private development)

Prerequisites: approved local Python/dependencies; disposable project; initialize metadata and create a task using the Phase 1/2 operational guides. No native process execution or host integration. Always use an explicitly registered root. Replace placeholder task, requirement, memory references and revisions with actual returned values. Use non-sensitive synthetic data.

## Read-only commands (Bash)
```bash
aserf query --root "$ROOT" --tool skill.list --args-json '{}' --json
aserf inspect --root "$ROOT" --kind skills
aserf inspect --root "$ROOT" --task-id "$TASK" --kind skills --args-json '{"skill_ids":["requirements-analysis"]}'
aserf inspect --root "$ROOT" --task-id "$TASK" --kind instructions
aserf inspect --root "$ROOT" --task-id "$TASK" --kind context --args-json '{"skill_refs":["requirements-analysis"],"source_refs":["req-REPLACE"],"max_bytes":12000,"classification":"INTERNAL"}'
aserf query --root "$ROOT" --tool memory.query --task-id "$TASK" --args-json '{"limit":20}' --json
aserf inspect --root "$ROOT" --task-id "$TASK" --kind memory --args-json '{"ref":"memory-REPLACE"}'
aserf inspect --root "$ROOT" --task-id "$TASK" --kind packet --args-json '{"ref":"context-REPLACE"}'
```
Omitting task-id for memory.query explicitly lists project-wide reference IDs (not raw content). Inspect needs explicit owning task. Historical packet retrieval is manifest only, subject to policy retention and invalidation; recompile fresh context as needed. Missing skills/tools, redaction and warnings are diagnostics, not approval or evidence.

## Governed writes
After reviewing the generated preview, use the same fields with --apply in an interactive local terminal, confirm the exact newly displayed digest, then inspect receipt and updated task revision. Raw JSON requests cannot confer mutation authority. The printed request ID binds idempotency; use an explicit unique --request-id for retry semantics, and do not reuse it for changed inputs. Example previews:
```bash
aserf govern --root "$ROOT" --action memory.put --task-id "$TASK" --expected-revision "$REV" --args-json '{"kind":"constraint","topic":"synthetic-rule","source_ref":"req-REPLACE","classification":"INTERNAL","retention_days":7}' --dry-run
aserf govern --root "$ROOT" --action context.capture --task-id "$TASK" --expected-revision "$REV" --args-json '{"skill_refs":["requirements-analysis"],"source_refs":["req-REPLACE","memory-REPLACE"],"max_bytes":12000,"classification":"INTERNAL"}' --dry-run
aserf govern --root "$ROOT" --action memory.forget --task-id "$TASK" --expected-revision "$REV" --args-json '{"memory_ref":"memory-REPLACE","reason_code":"owner-request"}' --dry-run
```
Memory.put optionally takes memory_ref to update the existing proposed pointer under revision validation. Memory.forget never physically deletes history or original source. No memory from unverified transcripts, secrets, real student/customer data, or another project. A context packet does not authorize any action. Run state check to verify storage independently.

## Instruction diagnostics
A standalone synthetic root AGENTS.md may contain a heading and a restrictive line such as `ASERF:DENY-PATH private/**`. This is a root-relative deny, never an allow. Arbitrary paths and raw text are not returned; unstructured text calls for manual review. The bounded local resolver is not a complete host instruction interpreter and does not replace established Phase 2 attestations.
