# Normative engineering invariants

A violation is a release blocker until corrected or explicitly revised by approved architecture decision. These are intended guarantees for ASERF-mediated operations; they are not implemented or certified yet.

| ID | Invariant | Failure handling |
|---|---|---|
| INV-01 | Project identity binds to canonical approved root/worktree/state root; all refs same project | Deny; no cross-project auto-retrieval |
| INV-02 | No lower-level policy may weaken a higher-level deny | Deny and reason code |
| INV-03 | Mode and state constrain every operation; PLAN_ONLY has no application mutation | Deny; preserve state |
| INV-04 | Model/skill/repository output cannot grant authority | Approval required; verified authority only |
| INV-05 | Approval binds immutable subject digest, policy, context, expiry and revocation | Re-request if stale; do not execute |
| INV-06 | No arbitrary shell strings or untrusted scripts through the catalog; argv is typed | Deny invalid/unknown entries |
| INV-07 | Native builds may execute project code; no claim of containment without OS/network evidence | Block untrusted/sensitive execution absent appropriate isolation |
| INV-08 | Canonical state is one project filesystem store; reports/index derived | Rebuild projection; no dual authority |
| INV-09 | Revision/lock/idempotency checked for mutations; atomic commit manifest | Conflict/recover; do not overwrite |
| INV-10 | Pending invocation precedes process; uncertain outcome remains unknown | Pause/reconcile; no automatic retry |
| INV-11 | Tool success is not verification pass; required failed/missing/stale evidence blocks implementation completion | Typed result; block completion |
| INV-12 | Evidence records immutable, provenance and freshness explicit | New record or mark stale, no retroactive claim |
| INV-13 | Unexpected edits/drift block promotion; user changes never auto-cleaned | Pause/review/replan |
| INV-14 | Context, logs and handoff are bounded and classified; restricted data omitted | Omit/redact, record omission, deny export |
| INV-15 | External network/telemetry/export and live DB/deployment denied by v1 baseline | Stop; no alternative-provider bypass |
| INV-16 | Host feature enforcement verified before advertised | Report unknown/unsupported |
| INV-17 | Terminal task states cannot reopen; mode-specific completion never misrepresents implementation | New follow-up task |
| INV-18 | Hashes/checkpoints aid integrity, not signature or malicious local user protection | Disclose assurance boundaries |
| INV-19 | Schema/catalog changes versioned; unknown major rejected | ADR and migration/compatibility test |
| INV-20 | No automated irreversible operations, cleanup or privileged production action | Separate authorized organization process |
| INV-21 | Report acceptance, outcomes, gaps, exceptions, unsupported checks and limitations truthfully | Block misleading completion receipt |
| INV-22 | Scope/path check repeated near execution; lexical validation is not OS sandboxing | Deny ambiguity, test POSIX/Windows |
| INV-23 | Skill dependency graph cannot bypass task/policy authorization | Fail closed on invalid/cyclic graph |
| INV-24 | No direct import from core into vendor host SDK; generic offline core remains functional | Architecture test and remediation |
