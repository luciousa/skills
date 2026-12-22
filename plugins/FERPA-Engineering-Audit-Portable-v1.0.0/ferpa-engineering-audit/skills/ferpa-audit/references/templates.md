# Audit templates

## Intake
- System name/version/commit, organization role(s), institution or vendor, coverage basis, attendance/record source, authorized review scope, environments, excluded paths, approved AI service, data restrictions.
- Legal/policy owner, operational and technical owners, review date; confirmation of synthetic/sanitized inputs.
- Relevant law, guidance, policy, scope limitations, sources checked/date.

## Data flow register (one row per distinct flow)
| Flow ID | Origin / data class | Maintainer | Subject/rights holder | Boundary/sink | Recipient | Purpose | Consent / exact exception | Direct control or agreement proof | Retention / holds | Evidence | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DF-001 | Synthetic assessment record | To verify | To verify | API → store | Internal role | To verify | To verify | To verify | To verify | None | UNKNOWN |

## Audit matrix
| Control ID | Authority/Class | Applies? rationale | Criterion | Evidence/ver. | Status | Gap and owner | Retest |
|---|---|---|---|---|---|---|---|
| F-10 | §99.31(a)(1)(ii) / law | Pending | Scope verified school officials | UNKNOWN | UNKNOWN | Request role/tenant evidence | Synthetic unauthorized record request |

## Finding
- Finding ID / title / discovery date:
- Control ID / legal section / source link / class:
- Status / severity / confidence / likelihood / impact:
- Version / file:line or approved evidence ID:
- Expected vs observed control / reachable path / impacted categories:
- Unknowns, test execution status, counterevidence:
- Recommendation / owner / dependencies / priority:
- Acceptance criteria / retest / residual risk and approvals:

## Disclosure basis decision (institution approval)
Recipient, purpose, record categories, applicable rights holder, consent/exception and exact conditions, recipient identity proof, direct-control evidence or required written agreement, downstream recipients, scope, recordkeeping and notice requirements, validity interval and approving owner. Missing required elements = hold recommendation. Do not include actual student records.

## Remediation and re-audit
| Finding | Priority | Proposed change | Owner | Dependency | Synthetic verification | Rollback/containment | Approval | Retest status |
|---|---|---|---|---|---|---|---|---|

## Release recommendation
- Decision: HOLD / CONDITIONAL (nonmaterial evidence only; no legal waiver) / READY FOR HUMAN REVIEW.
- Commit/build/config/environment, timestamp, reviewed components, test results with actual run evidence, required notices/contracts/controls, open blockers, unreviewed surfaces and owner sign-offs.
- Material unresolved legal-basis/authorization gaps or confirmed high/critical exposure = HOLD.
- Privacy/legal sign-off, engineering/security sign-off and institution data owner review as applicable. Acceptance never replaces actual legal obligations.

## Evidence register
Evidence ID; type (source/test/runtime/contract/policy/human); date; version/commit/config; location (access-controlled); control(s); scope; redaction status; reviewer; decision; expiry/next refresh. Avoid secrets and raw education records.
