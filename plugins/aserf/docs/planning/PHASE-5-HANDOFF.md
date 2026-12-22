# Phase 5 handoff — Checkpoint, Recovery and Handoff

**Requires separate owner approval.** E09, private local development, preserve Phase 0 contracts and Phase 1–4 journal semantics. Verify this release manifest, rerun source and installed wheel suites. The Phase 4 runner admits only an isolated synthetic check, not project build/test execution; do not infer additional authority.

## Proposed implementation increments
1. Define schema-bound checkpoint creation with task identity, exact revision, current state, workflow mode, plan/scope/instruction/policy/context refs, repository digest, pending invocation refs, outstanding required criteria, dependencies and explicit unknowns. Bound and classify all content; never preserve raw secret or private transcript.
2. Implement interruption capture and handoff generation as explicit metadata operations. Resume is a proposal, not an automatic replay or new authority. Revalidate root/worktree identity, Git HEAD/index/scope, repository omissions, task revision, instruction report, policy, approval validity and required evidence; unknown blocks unsafe progress.
3. Design recovery of uncommitted staging and stale writer locks with read-only diagnostics, explicit owner confirmation, provenance and an independently tested recovery protocol. No automatic deletion, lock stealing, repository reset/clean/checkout, or silent rewriting. Reconcile pending invocations as unknown unless authorized evidence proves an outcome; never automatically retry.
4. Design bounded backup/export of ASERF metadata only, with manifest, classification, explicit destination, verification and restore preview. No external network or arbitrary writes; preserve source, avoid cross-project identity transfer and destructive overwrite. If physical backup/restore scope cannot be safely implemented, stop at preview and test ledger.
5. Verify crash cases, corrupted manifests, stale context/memory, changed policy/approval, changed HEAD/index, restored identity, idempotency and unsupported capabilities. Validate installed package separately.
6. Deliver checkpoint algebra, recovery protocol, handoff templates/guide, exact evidence, test ledger and separately gated next handoff. Keep application verification, completion review, managed authority, general runners, physical retention purge and cross-platform support closed until independently authorized and demonstrated.

## Exit
Local synthetic checkpoint and handoff integrity; test-backed recovery only where proven, explicit uncertainty otherwise. Do not label resumed or completed if applicable guards remain unimplemented.
