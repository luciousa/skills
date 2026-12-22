# Example — controlled offline planning delivery

Use a disposable one-file tracked synthetic Git fixture and generic synthetic bootstrap opt-in. See [operational guide](../docs/architecture/PHASE-5B-USAGE.md) for exact contract and commands. Every mutation individually previewed and confirmed; use actual returned revisions and refs, not an unattended script.

1. Initialize; PLAN_ONLY task -> DISCOVERY -> INTERNAL read_workspace/write_aserf_state scope to fixture.txt -> PLANNING.
2. Create exact constraint and three required predicates; plan links requirement, criteria, scoped paths and steps.
3. Create suspending checkpoint, handoff and explicit resume to PLANNING using successor checkpoint. Capture fresh context with scope/requirement/plan.
4. Capture repository and diff unchanged baseline, record system advisory review, trace each predicate.
5. Prepare, then finalize separately; final receipt COMPLETED in PLAN_ONLY only. Verify fixture source unchanged.
6. Backup, physically reconstruct private inert fixture restore, inspect replay and manifest; check same-schema compatibility.
7. Negative fixture: change source before finalize; receipt blocked, changed file preserved, no application completion. Pause/cancel stale READY, replan new task if authorized.

No general native check, fake human independence, arbitrary criterion pass or active journal replacement.
