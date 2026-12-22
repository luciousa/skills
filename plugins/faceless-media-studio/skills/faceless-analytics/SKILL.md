---
name: faceless-analytics
description: Analyze verified channel metrics and audience retention with correctly scoped denominators, comparative cohorts and actionable insights.
---

Read [operating rules](references/operating-rules.md) before proceeding. Use them even when called directly, outside the Studio director. When platform policy, licensing or connected tools apply, consult [verification sources](references/verification-sources.md) or [optional tool adapters](references/tool-adapters.md).

# Channel Analytics

## Inputs
User export or authorized analytics, date range, platform, format, time zone, total vs unique metrics, video IDs and goals.

## Procedure
1. Validate metric definitions and granularity from platform; record data source, window, freshness and missing values. Do not fabricate inaccessible data.
2. Separate long-form vs short-form cohorts; compute CTR = clicks/impressions where applicable, watch time, average view duration, average percentage viewed, subscriber conversion, returning viewers and cost/time per video with denominators.
3. Compare similar duration/age windows, avoid totals masking differences, use medians and distribution; flag low sample sizes and anomalies.
4. Map retention dips to actual timestamps and script beats if data exists; propose alternative explanations; do not equate correlation with causation.
5. Diagnose bottleneck: reach, packaging, retention, conversion, repeat viewers or production efficiency; propose one prioritized experiment with baseline and measurement window.
6. Report actual results, assumptions and known limitations; update channel learning log and choose next review date.

## Deliverables
Metrics table; cohort comparison; diagnostic findings; evidence/confidence; prioritized experiments; metric definitions and review date.

## Stop condition
No percentage calculation with zero/missing denominators; no invented averages, private data, guaranteed outcomes or cross-platform metric equivalence.

## Example request
Review my last 10 videos and tell me where viewers stop watching.
