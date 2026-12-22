# Phase 4 — Repository Observation and Native Verification: scoped completion gate

Date: 2026-12-20 | Private development 0.4.0 | Owner expressly approved Phase 4.

**Scoped local repository observation and synthetic verification implementation complete, not full E07/E08 or v1.0 acceptance.** This release preserves the master, 34 record schemas, 52 tool contracts, Phase 1–3 journals and default-deny no-command policy. One explicitly opted-in fixed native synthetic command is implemented and exercised in Linux. No general project code execution, application mutation or production operations.

| Increment | Disposition |
|---|---|
| Entry | Phase 3 ZIP digest and 331 covered file hashes verified (332 archive files including manifest); 207 entry regressions pass |
| Bounded repository discovery | Direct conventional Git SHA-1 index v2 and HEAD/refs, scoped content digests, bounded name/type inventory, no runtime Git subprocess |
| Change/drift detection | Explicit local confirmed snapshot and changeset with current scope binding, omitted/unknown rows, conservative metadata and scoped drift, no destructive rollback |
| Command catalog and profiles | Schema-validated fixed generic-only synthetic.equal; default empty allowlist, explicit fresh generic-only initialization opt-in; other profiles planning only |
| Authority | Current R2 IMPLEMENT approved plan, INTERNAL read/write/native scope, exact local confirmation and fresh repository, executable identity and instruction diagnostics; old general native policy remains denied |
| Process | Fixed worker launched only after pending transaction; Linux user/network/mount/PID isolation, empty chroot, no-new-privileges/capability drop checks; no general arbitrary-code sandbox |
| Result | Normalized pass/fail, absent executable, blocked/no-run, timeout, interrupted, unknown, drift, bounded/redacted output; no raw logs retained |
| Evidence and trace | Journaled invocation, verification-run, policy-decision and evidence records; synthetic check never satisfies application acceptance criteria |
| Recovery boundary | Pending and uncertain result visible, no automatic repeat; explicit abandonment records unknown; stale lock/staging recovery deferred |
| Tests and distribution | See actual source and isolated installed wheel QA ledger; no public publication |
| Handoff | ADR-031–034, operational guide and separately gated Phase 5 |

## FR/NFR trace disposition

| Requirement | Current disposition |
|---|---|
| FR-008 | PARTIAL — bounded Git index/HEAD, selected exact bytes; no complete Git status or unscoped dirty bytes |
| FR-009 | PARTIAL — explicit bounded/unknown/omitted metadata and receipts; no universal claim classification |
| FR-021 | PARTIAL — baseline/changeset records, name/index/HEAD and scoped drift blocks; no full out-of-scope byte diff or rename detection |
| FR-022 | Scoped PASS for one fixed synthetic command; general application verification and other profile commands not implemented |
| FR-023 | Scoped PASS synthetic pass/fail, missing/unknown, timeout/interrupted, bounded normalization; not full framework integration |
| FR-031 | PARTIAL — generic-only command policy; proposed .NET/Nuxt/SQL Server/PostgreSQL clues, not verified profiles |
| FR-049 | Scoped PASS fixed worker bounded output and no raw logs; no generalized artifact capture |
| FR-050 | PARTIAL — bounded timeout, interruption, pending crash detection and unknown abandonment; full recovery/cancellation orchestration deferred |
| NFR-010 | PARTIAL — 2,000 directory entry and 10,000 index entry caps; 10,000-file benchmark not run |
| NFR-011 | Scoped PASS bounded synthetic output/time, scope observation limits and one pending invocation |
| NFR-024 | Scoped PASS no arbitrary shell strings, no destructive recovery/production operations exposed; not a security audit |

## Acceptance scenario disposition

- AC-08/AC-33: scoped fixed-command argument denial/no arbitrary command; full command matrix deferred.
- AC-09: scoped hostile instruction diagnostics block repository observation; full host interpretation deferred.
- AC-10/AC-28: partial exact scoped drift and HEAD/index/name metadata; complete outside-scope edits unknown.
- AC-11: scoped actual isolated nonzero synthetic exit and fail result, not application verification.
- AC-12: scoped missing executable/unavailable isolation blocks or marks uncertain; no false pass.
- AC-13/AC-14: scoped timeout, explicit output cap and interrupted status using test-only fixed-worker variants.
- AC-17: partial simulated pending/receipt crash, no retry; full owner-mediated recovery deferred.
- AC-21: partial no raw output and heuristic sensitive input omission; no DLP guarantee.
- AC-32: NOT RUN, integrated product not available. No complete 36-scenario matrix claimed.

## Important limitations and risk decisions

The bounded observer supports conventional SHA-1 Git v2 index, no runtime Git process; branch name is not returned, only digest. Ignore classification is local literal subset; incomplete/unsupported rules produce unknown, actual Git global/complex/nested ignore parity not claimed. Outside-scope file contents not read; outside-scope name/type and staged metadata drift observed, not all content edits. No full dirty/rename/submodule/worktree or SHA-256/v4 support. No TOCTOU assurance against hostile local filesystem writers. Metadata aggregate hashes and scoped path names remain private.

The runner is deliberately restricted to integer equality in an empty root. Namespace identities and capability-drop verified by the worker; no general arbitrary-program sandbox, no claimed network penetration test, no project files mounted. Trusted system executable and filesystem assumptions are local, not protection from malicious user/OS administrator. General process runner, actual .NET/Nuxt application builds/tests, SQL/database access, managed authority, host hooks, workflow verification/completion gates, full physical retention purge and backup/restore remain unavailable. Windows/macOS and Linux distributions beyond this environment not validated. No external services, package downloads, deployment or sensitive real data.

The initial regression run exposed a doctor capability-label compatibility issue, corrected with legacy output preserved. Success reported only for final source/installed tests. No user project was edited. The separate Phase 5 handoff requires owner approval.
