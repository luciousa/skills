# Threat model and assurance register (design)

Assets: source and configuration, project memory, task/evidence records, approval authority, local account, native command environment, private organization data. Potential adversaries: malicious project content; untrusted model output; compromised build script; inadvertent operator; unauthorized local process; compromised dependency. A malicious OS administrator/local user rewriting all records is outside local integrity guarantees.

| Threat ID | Threat | Prevent/detect controls | Required test | Residual |
|---|---|---|---|---|
| TH-01 | Prompt injection | Independent policy; classify untrusted content | AC-09 | Host may act outside ASERF |
| TH-02 | Path escape / junction | Canonical root, platform checks, denial | AC-07 | TOCTOU absent OS isolation |
| TH-03 | Command injection | Typed argv, approved executable/catalog | AC-08 | Legitimate build code executes |
| TH-04 | Replay / forged approval | Authority provenance/digest/expiry/revocation | AC-05/06/16/35 | Local consent not enterprise IAM |
| TH-05 | Evidence fabrication/staleness | Immutable receipt, invalidation, gate checks | AC-11/12/15/36 | Local attacker can rewrite files |
| TH-06 | Cross-project disclosure | Per-project roots/index/references | AC-01/24 | OS permissions remain required |
| TH-07 | Secret or restricted data leakage | Minimal logs/context, omission, no egress | AC-21 | Redaction is imperfect; omit on uncertainty |
| TH-08 | Concurrent writes / state corruption | Lock, expected revision, staging/commit, restore | AC-17/18/29 | Unsupported network FS |
| TH-09 | Native process side effects/egress | trusted repo, policy, isolation, no credentials | AC-33 | CLI alone not sandbox |
| TH-10 | Denial of service | quotas, bounded reads, output, timeout | AC-13/14 | System resource isolation external |
| TH-11 | Adapter false enforcement | capabilities with test receipts, fallback | AC-22/30 | Unmediated host actions |
| TH-12 | Supply-chain compromise | approved pinned dependencies, review release checksums | release gate | Trust chain requires operations |
| TH-13 | Unauthorized deployment/live DB | default deny, no catalog entry | security negative test | Existing privileged external tools separate |
| TH-14 | Misuse of state exports/backups | destination/class validation, permissions, explicit review | AC-24 | Copies/retention beyond control |

Assurance levels: design declared → fixture scenario passed → runtime tested on named OS/host → approved for specific organizational use. Never skip a level. The Phase 0 QA report only supports design artifact consistency; it is not a system penetration test, legal compliance assessment, or operational certification.
