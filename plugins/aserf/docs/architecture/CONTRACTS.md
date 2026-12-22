# Normative contract guide — baseline 1.0.0

## Precedence and intent

The approved master specification establishes product intent. The JSON Schemas, tool catalog, workflow catalog and invariants here establish the concrete Phase 0 design constraints. Differences from the master's illustrative examples (e.g. explicit schema_version on every record, record_id separate from task_id, SHA-256 prefix, closed payloads) are deliberate contract formalizations. Any material disagreement requires an ADR and review.

## Schema registry

The schemas in `schemas/v1` use JSON Schema Draft 2020-12 with offline resource identifiers under `https://aserf.local/schema/v1/`. The URI is an identifier, not a network endpoint. Implementations must construct a local registry, forbid remote retrieval, enable format checks for UUID and RFC 3339 UTC timestamps, reject duplicate JSON keys and reject unsupported major versions. Every record carries schema identity/version. Unknown properties are rejected for canonical records unless an explicitly defined extension object allows them.

Record IDs are stable constrained strings; project/task IDs are UUIDs. `revision` is monotonic within logical record identity. All record references must be resolved in the active project and appropriate task, with correct type/revision; JSON Schema alone does not enforce this. Record referential checks, lifecycle, decision/authority, timestamps, semantic constraints and cryptographic recomputation belong in runtime services.

## Contract families

| Family | Schemas | Semantic checks beyond shape |
|---|---|---|
| Configuration | project, policy, profile | Root/state mapping, locked policy, profile allowlist, deny precedence |
| Workflow | task, scope, requirement, plan, decision, approval | Revision, mode transitions, approvals, dependency DAG, scope/digest |
| Observation | snapshot, changeset, evidence, claim, artifact | Real root/path, hashes, freshness, classification, provenance |
| Verification | command, invocation, verification-run | Cataloged executable, argv validation, process receipts, check outcome |
| Review/trace | review, finding, trace-link, completion | Authority and independence, criterion evidence, unresolved blockers |
| Continuity | checkpoint, memory-item, context-packet, handoff | Project isolation, retention, freshness, pending action reconciliation |
| Storage/control | event, transaction, idempotency, policy-decision | Atomic commit, monotonic event chain, idempotency payload, policy checks |
| Integration | skill, adapter-capabilities, tool-request, tool-result | Manifest graph, contract version, catalog, actor authority |

## Tool request lifecycle

1. Parse strict JSON; verify envelope and schema version.
2. Resolve catalog ID and release availability. Validate `args` against per-tool args schema. Any nested generic object (e.g. catalog command args) is validated against selected command's own schema before execution.
3. Resolve project identity/task context under caller-approved root. Only explicit bootstrap operations may omit project ID; only catalog-marked project-level actions may omit task ID. Required mutation expected revision and policy digest must be current. All actual operations must evaluate policy; an unknown command or capability is denied.
4. Distinguish claimed actor from authoritative actor. Validate current task mode/state, command/path classes, risk, approval subject and freshness.
5. For state mutation, enforce idempotency key and revision; for process, record pending invocation before launch. No external action on dry-run.
6. Emit a typed result and receipt/audit refs; validate success data against catalog schema. For failure use typed error and safe diagnostics. Store actual check outcome independently.
7. Generate reports from canonical records; output JSON only on stdout in machine mode.

Tool IDs are dot-separated canonical equivalents of CLI names in the specification (e.g. `verify.run`, `task.create`). Tool catalog specifies authorization class, required IDs/revision, release target, argument schema, success data schema. An operation-specific candidate record supplied by caller is a **proposal**, not authoritative existing state; runtime assigns/validates identity, actor and revision before committing it. Non-success diagnostic data must not be treated as typed success data.

## Canonical digest v1 (ADR-014)

Canonical JSON byte encoding for ASERF-controlled records: UTF-8, strict JSON parser rejecting duplicate keys, integers/booleans/null/strings/arrays/objects only for digest subjects (no floats or non-finite numbers), sort object keys by Unicode code point, no insignificant whitespace, preserve string code points exactly; no automatic Unicode normalization. For Python reference serialization use `json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")` after explicit integer-only/duplicate-key validation. This is ASERF canonicalization, **not a claim of RFC 8785 conformance**.

- Digest format `sha256:` plus 64 lowercase hex characters.
- Raw source and artifact bytes are hashed directly, without newline normalization.
- Self-digest computation excludes only that designated digest field, never unrelated fields. Record schema version, project/task identity and subject kind are included.
- Approval subject comprises exact approved plan/scope/action/command/export snapshot and policy digest. Define a domain-separated subject object e.g. `{"domain":"aserf.approval-subject/v1","project_id":...,"task_id":...,"subject_kind":...,"subject":...,"policy_digest":...}`.
- Content digests are integrity/provenance signals, not authority or digital signatures. Runtime must re-evaluate approval independently and maintain freshness.

## Workflow semantics

The workflow catalog defines all initial modes and explicit transition guards. IMPLEMENT approval is required for switching into active implementation even for R1; a plan-only task never performs application mutation. DISCOVER and HANDOFF have their own deliverable semantics. VERIFY_ONLY/REVIEW_ONLY may truthfully complete delivery of a report that documents failures only when the task's accepted report criteria allow that; this never flips a failed test or declares the underlying application verified.

Terminal states cannot reopen. Paused resume only restores the recorded prior permitted state or returns to DISCOVERY/PLANNING when that mode allows and revalidation requires it. Re-evaluate guards; never use a pause/resume transition to promote past approval or verification. Cancellation from CREATED or PAUSED retains changes. No auto-rollback.

## Approval authority and evidence

Schema `approval` shape alone is not proof of permission; an assistant or forwarded text cannot grant it. The local interactive capability can represent explicit current OS-user consent only; managed project authority requires authorized external organizational mechanism. Expiry, revocation, subject digest, policy digest, scope, project, risk, actor authority, and action must all match before execution and completion when required.

Evidence receipt is not a pass. Tool operation status, native process exit, parser result, check outcome, criterion outcome and task outcome are separate. Block required checks with unknown/not-run/stale/failed. A review of failure is allowed, completion of underlying IMPLEMENT is not. An exception needs an explicit authorized policy route and remains visible; it never changes a failed result.

## Profile and adapter bootstrap

Catalog profile entries are detection clues, not permission. Actual commands/host paths are unresolved until inspected. Generic CLI is first. Provider-specific support is unverified; every host capability requires tested version and provenance. No default network, external exports, database connections or production operations in v1.
