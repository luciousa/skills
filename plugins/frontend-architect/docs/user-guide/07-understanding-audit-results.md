# Understanding your audit

## FQI at a glance
The Frontend Quality Index is a weighted expert heuristic, not a certified grade. The application type changes emphasis: enterprise prioritizes architecture and usability; SaaS balances UX and engineering; marketing emphasizes business effectiveness; consumer emphasizes interaction and responsive behavior.

| Score | Meaning |
|---|---|
| 90–100 | Excellent |
| 80–89 | Strong |
| 70–79 | Acceptable with gaps |
| 60–69 | Significant deficiencies |
| Below 60 | Major remediation |

Coverage shows how much of the weighted audit was actually assessed. Below 60% is provisional. No assessed dimensions means no score.

Example: SaaS screenshot with usability 80, visual 90, content 70; weights 20, 15, 5. Weighted score = 82.5 with 40% coverage. This is a partial audit and says nothing about unassessed security or performance. Critical findings are reported independently.

## Read evidence labels
| Label | Meaning |
|---|---|
| Observed | Directly visible in supplied evidence |
| Measured | Actual measurement with method/context |
| Researched | Supported by consulted source |
| Inferred | Professional judgment or hypothesis |
| Not assessed | Insufficient evidence or tools |

## Prioritize
Critical: essential task failure, severe exclusion or security exposure. High: major impact. Medium: meaningful deficiency. Low: minor. Informational: optional opportunity. Evaluate impact, urgency, effort and dependency before selecting changes. Compare before/after only with matching scope, profile and conditions.

If the response claims precise conversion lift or performance from a screenshot, ask for evidence and correction. Do not use FQI as an accessibility certificate or release gate by itself.
