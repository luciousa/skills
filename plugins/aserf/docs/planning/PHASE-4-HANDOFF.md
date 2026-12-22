# Phase 4 handoff — Repository Observation and Native Verification

**Not authorized by Phase 3 completion.** Reconfirm owner approval, scope and trusted environment before any runner work. Verify release manifest, rerun source and installed tests, and preserve canonical schemas/catalogs plus legacy journal semantics.

## Proposed work (E07 and E08)
1. Define bounded read-only repository inventory and baseline/diff observation: Git identity, tracked/untracked/ignored status subject to explicit policy, symlink/traversal rejection, concurrent edits and drift. Do not reset, clean, checkout, alter user files or assume repository status from documentation.
2. Define profile-bound closed command catalog with explicit executable identity, argument schema, allowed root, sanitized environment, resource/output limits, timeout, cancellation, failure, and no shell interpolation or arbitrary command string.
3. Design and validate pending invocation, subject-bound approval/consent, normalized result/receipt and provenance trace. Distinguish missing executable, failed verification, skipped, unverified, success and interrupted operation.
4. First execute only harmless synthetic local fixtures when actual authority and isolation are verified. No network, provider credentials, deployments, live databases or production mutation. If sandbox/isolation cannot be established, leave native runner unavailable and record blockers.
5. Reconcile instruction review and policy deny precedence before any executable action. Preserve explicit memory scope and no authority from model/context.
6. Add negative and crash/replay tests, package and handoff with exact observed evidence. Do not claim Windows/macOS, enterprise authorization or all 36 scenarios without running them.

## Exit gate
Evidence-driven local inventory and safe named verification only in authorized sandbox; no general application write capability. Report partial requirements and actual tests, preserve receipts and trace, no forced Phase 5 transition. Phase 5 checkpoint/resume design and physical retention/managed authority remain separately gated.
