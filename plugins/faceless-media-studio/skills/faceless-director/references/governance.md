# Governance workflow recipes

Select only the relevant recipe(s). Apply operating rules and record state.

## Contents
- faceless-compliance: Copyright and Platform Compliance
- faceless-qa: Final Quality Assurance
- faceless-monetize: Monetization Readiness
- faceless-cfo: Creator Economics
- faceless-automation: Supervised Automation

---

## Recipe: faceless-compliance

### Copyright and Platform Compliance

#### Inputs
Asset ledger, source links/terms, script/video, intended platforms/regions, AI/voice/music uses and commercial relationships.

#### Procedure
1. Inventory each source/asset including stock, generated images, voices, music, clips, screenshots and quoted text; record owner/license URL/date, permission scope, platform, attribution and evidence.
2. Verify current platform policies and relevant official sources; distinguish copyright permission from reused/inauthentic content eligibility. Original value must be substantive, not superficial template changes.
3. Identify realistic synthetic content and other AI-related labeling obligations per platform, including generated reconstructions; obtain valid consent for real-person voice/likeness or omit.
4. Check affiliate, sponsor and material relationship disclosure placement and local requirements; confirm music rights separately for each destination; don't assume a platform library is globally licensed.
5. Flag privacy, deceptive claims, safety, sensitive topics, children-directed settings and audience classifications; seek qualified rights/legal review as appropriate.
6. Issue PASS/CONDITIONAL/HOLD with specific remedial actions and evidence; rerun after changes and require separate final publish approval.

#### Deliverables
Rights ledger, disclosure checklist, originality rationale, policy sources/as-of date, blockers, corrective options and verdict.

#### Stop condition
Unknown rights, misleading content, unverified material claims or required missing disclosures => HOLD. Do not provide legal clearance or guarantee monetization.

#### Example request
Review a video containing licensed stock, AI narration and an affiliate link.


---

## Recipe: faceless-qa

### Final Quality Assurance

#### Inputs
Actual final media if accessible, script, storyboard, captions, metadata, rights log, fact check and target platform specs.

#### Procedure
1. Confirm file identity/version and access. If actual playback/video inspection is unavailable, label draft-package review and mark playback checks UNVERIFIED.
2. Inspect the full actual video where possible; check promise/payoff, factual/logical consistency, original contribution and pacing against script.
3. Verify asset provenance, consent, licenses, credits, sponsorship and required AI labels; run compliance checks with current official sources.
4. Verify audio, pronunciation, captions sync/readability, visual text, cuts, safe areas, aspect ratio, duration, resolution and artifact errors using actual export info.
5. Review titles, thumbnail, chapters, links, audience settings and platform-specific metadata; mark PASS/FAIL/UNVERIFIED and severity.
6. Produce fixes by timestamp or asset ID, conduct focused re-review after changes, and require explicit owner sign-off before handoff to publishing.

#### Deliverables
QA checklist, actual inspection scope, defects/severity/owners, final status READY FOR APPROVAL or HOLD, version and review date.

#### Stop condition
Do not claim file playback or PASS without evidence. Any material rights, accuracy, safety or export defect blocks publication.

#### Example request
Review this rendered original video and its captions for upload readiness.


---

## Recipe: faceless-monetize

### Monetization Readiness

#### Inputs
Platform, country/region, account type/status, verified metrics/date range, content portfolio, revenue goals and disclosures.

#### Procedure
1. Verify current official rules and region availability; separate early fan funding, ad revenue, creator rewards, invitations and eligibility versus actual acceptance.
2. Compare verified subscribers/followers, valid qualified views, watch time, uploads and other conditions for the specific window; don't mix platform/format counters.
3. Audit portfolio originality and policy compliance; identify repeated templates, reused media or uncertain rights and remediate before applying.
4. Explore affiliate, memberships, sponsorships or owned digital resources based on real audience fit; verify terms and disclosure requirements rather than assuming eligibility.
5. Model hypothetical revenues separately from actual payout data and account for delay, fees and uncertainty; maintain zero-revenue plan.
6. Provide gap-to-eligibility table, next milestones and safe application instructions; if access missing request user-confirmed data.

#### Deliverables
Region-specific verification sources/as-of date; requirement vs actual vs gap table; compliance risks; revenue options and next steps.

#### Stop condition
Never guarantee acceptance, promise earnings, request AdSense credentials, buy engagement or fabricate qualified watch hours.

#### Example request
Am I eligible for YouTube ad revenue with these Studio metrics?


---

## Recipe: faceless-cfo

### Creator Economics

#### Inputs
Cash cap, recurring subscriptions, per-credit costs, actual production volume/time, verified revenue and optional assumptions.

#### Procedure
1. Separate incremental cash, allocated existing subscriptions, one-off expenses, variable costs and labor/opportunity cost; label currency and period.
2. Compute cost/video = attributable production costs / completed videos, cost/hour and gross revenue by stream. Distinguish earned from received cash and exclude unknown data.
3. For illustrative platform RPM scenarios use revenue = views * RPM/1000 under the correct view denominator only after monetization; break-even views = 1000*cash costs/RPM when RPM>0. Include zero-revenue case.
4. Build conservative/base/upside ranges with explicit assumptions; account for affiliate conversion, fees, refunds, tax exclusion and credit overages where relevant. Do not present forecasts as evidence.
5. Track fixed vs variable costs and staged cap; calculate runway if budget and monthly burn supplied; suggest reduce tooling before scale.
6. Propose go/hold/stop decisions, next review and measurable thresholds; do not purchase subscriptions or transact.

#### Deliverables
Cost ledger, per-asset economics, cash vs labor, hypothetical scenario matrix, break-even assumptions, cap and stop/continue recommendation.

#### Stop condition
No guarantees or invented RPM; actual expenses/revenue require user-supplied or authorized data. No spending.

#### Example request
Model a $30/mo channel at hypothetical $0, $1 and $3 RPM with 20,000 views.


---

## Recipe: faceless-automation

### Supervised Automation

#### Inputs
Desired workflow, available tools, accounts/scopes, frequency/time zone, budget, content policy constraints and approval preferences.

#### Procedure
1. Map manual tasks and promoted candidates for automation; begin with research reminders, draft calendars, asset lists and metrics summaries rather than unsupervised publishing.
2. Define input/output contracts, content IDs, statuses, version fingerprint, prerequisites and a human approval task before paid generation or external actions.
3. Discover actual connected capabilities; use official APIs/integrations only. Provide manual fallbacks when absent; no embedded keys or credentials.
4. Design idempotence keys, retries for definite safe failures, stop on ambiguous success, rate/cost limits, exception queue and audit log.
5. Define schedule/time zone and realistic scope; recurring publishing/spending requires separate explicit authority and platform compliance. Never activate an automation merely by drafting a plan.
6. Dry-run with fictional data; inspect failure cases (missing rights, provider failure, budget overrun, revoked approval, duplicate post) and specify a rollback/stop path.

#### Deliverables
Workflow map, approval matrix, state schema, failure handling, test cases, optional automation proposal and explicit activation boundary.

#### Stop condition
Do not set up live scheduling, background jobs, paid calls or account changes without explicit user approval and verified tool support.

#### Example request
Design a weekly draft-only workflow that researches ideas and prepares scripts but never posts.
