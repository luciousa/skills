# Policy baseline and authority model

## Deny precedence

Locked organization requirements > framework safety invariants > approved project policy > profile restrictions/catalog > task mode/scope/risk/approval > skill/host request. Intersection of allowances and union of denies. Do not evaluate by permissive fallback. Malformed/unknown policy fails closed. Organization policy ingestion and identity-backed approval are not implemented at Phase 0; use only sanctioned configuration with an authorized owner and verified identity assurance before enterprise use.

| Operation | DISCOVER / PLAN_ONLY | IMPLEMENT | VERIFY_ONLY | REVIEW_ONLY / HANDOFF |
|---|---|---|---|---|
| Read allowed project files, generate local ASERF metadata | Scoped | Scoped | Scoped | Scoped |
| Change application source | Deny | Explicit approval + scope; initial core does not directly mediate edits | Deny | Deny |
| Native build/test | Deny unless separate allowed discovery-only safe probe | Authorized catalog and environment | Authorized catalog and environment | Deny |
| Install/update dependencies | Deny | Separate user/organization authorization; no default catalog | Deny | Deny |
| Live database/production/deploy/destructive commands | Deny | Deny | Deny | Deny |
| External network/telemetry or export outside approved local state | Deny | Deny | Deny | Deny |

Approved local state backup/restore is separate state operation and destination validation, not an external transmission entitlement. Any future export requires explicit revised policy and release decision. Profile commands are not created or executed automatically based on file names.

## Approval subject

Bound project/task, subject kind, exact current digest, constraints, policy digest, issuing authority and authenticity, issuance/expiry and current revocation. Proposed default max lifetime 24 hours, shorter for managed policy. Task mode IMPLEMENT requires explicit scoped plan approval. R2/R3 have stronger review and risk guard; R4 blocked by default. Local confirmation evidences current local user consent, not organizational decision authority. Assistant-generated approval documents never satisfy gate.

## Data policy

Classification PUBLIC / INTERNAL / CONFIDENTIAL / RESTRICTED. Default context local INTERNAL or lower; CONFIDENTIAL requires narrowly approved handling local only; RESTRICTED omitted from default tools/records entirely. No student/customer data, production credentials or raw private transcripts in fixtures. Redaction first, bound file/byte counts, record omissions without sensitive contents. Audit event references evidence, not full raw output. Retention defaults task receipts 180 days, checkpoints 90 days after safe closure, raw logs off by default (if authorized up to 30 days), context 7 days. Retention requires operator review for organizational rules. Deletion does not guarantee removal from Git/backup/host histories.

## Path policy

At action time normalize path with platform semantics and verify actual resolved target is within canonical allowed root; reject absolute paths except explicit bootstrap root/approved external mapping, parent traversal, ambiguous drive, UNC/device path, alternate data streams, NUL/control chars, junction/symlink escape, case-insensitive collisions when applicable. Deny patterns apply to normalized relative paths and targets. Resolve existing parents for new files, re-check close to action. Do not promise race-proof containment without OS sandbox. Lexical schema restrictions are preliminary only and conservative.

## Release enforcement

The runtime policy engine is Phase 2. Phase 1 implements strict admission, root checks and storage invariants first. Do not expose a process runner until approval/policy guard tests pass. No production credential use, network or real sensitive data in design or unit tests.
