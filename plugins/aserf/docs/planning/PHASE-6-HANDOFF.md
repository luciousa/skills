# Phase 6 handoff — pilot and v1.0 release (conditional)

**Requires separate owner approval. Do not begin a pilot until prerequisites below are closed.**

The master §19.7 defines Phase 6 pilot and v1.0 release. The authorized Phase 5 continuity increment is scoped; broader §19.6 delivery criteria remain incomplete. Do not reinterpret 0.5.0 as a full v1.0 runtime.

1. Verify release checksum and manifest; rerun all source and independent installed-wheel tests. Confirm synthetic isolation and the exact operating system/environment.
2. Close deferred master Phase 5 delivery prerequisites with owner-approved scope: review records, negative findings, evidence currency/trace, completion gate and final receipt; application-specific native checking only with independently demonstrated command admission/isolation. No automatic completion from a synthetic primitive.
3. Design and test safe authorized fixture restore and migration (including incompatible schema rejection, no overwrite, rollback/recovery protocol) distinct from current read-only restore preview. Expand instruction and repository coverage or explicitly block unknown. Enforce no mixed-version concurrent writers.
4. Demonstrate harmless end-to-end synthetic workflow including interruption/resume, fresh context, approval, review, evidence and blocked negative paths; document AC coverage and unresolved gaps.
5. Only after independent gate review, select a small authorized personal repo/task in PLAN_ONLY; then separately approved controlled IMPLEMENT. Measure time, operational overhead, reliability and failure modes.
6. Release with install/uninstall docs, tested platform matrix, security policy, exact receipts, supported features and known limits. Any Lumina/DARTS pilot requires separate CCPS organizational authorization, sanctioned tools and data policy. No production/student data.

If any prerequisite fails, report blocker and remain at scoped private alpha. Adapter work (§19.8) remains separate. No Phase 6 code or pilot work has begun.
