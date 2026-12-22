# Frontend Quality Index (internal heuristic, not certification)
Dimension order: usability, visual, accessibility, architecture, performance, responsive, business, content.
- Enterprise: 20,10,15,20,10,10,5,10
- SaaS: 20,15,15,15,10,10,10,5
- Marketing: 15,20,10,5,10,10,25,5
- Consumer: 25,15,15,10,10,15,5,5
Rate each assessed dimension 0–100 with explicit rationale: 90–100 excellent, 80–89 strong, 70–79 acceptable with gaps, 60–69 significant deficiencies, below 60 major remediation. Use coarse estimates rather than false precision. Mark unsupported dimensions not assessed; partial evidence must be labeled and narrow the assessment scope. Score = sum(weight × score)/sum(assessed weights). Coverage = sum(assessed weights)/100. If no dimensions assessed, no score. Report coverage and evidence type alongside score; below 60% coverage label provisional, not comparable to full audit. Report critical issues independently. Compare before/after only under equivalent scope, weights and conditions.


## Weight table (percent)
| Dimension | Enterprise | SaaS | Marketing | Consumer |
|---|---:|---:|---:|---:|
| Usability | 20 | 20 | 15 | 25 |
| Visual | 10 | 15 | 20 | 15 |
| Accessibility | 15 | 15 | 10 | 15 |
| Architecture | 20 | 15 | 5 | 10 |
| Performance | 10 | 10 | 10 | 10 |
| Responsive | 10 | 10 | 10 | 15 |
| Business | 5 | 10 | 25 | 5 |
| Content | 10 | 5 | 5 | 5 |

## Worked example (illustrative, not measured)
SaaS screenshot: usability 80 (20%), visual 90 (15%), content 70 (5%). Other dimensions not assessed. Weighted numerator = 1600 + 1350 + 350 = 3300. Assessed weight = 40. Score = 82.5/100; coverage = 40%. Report as provisional, not a full audit; do not award accessibility or performance scores based on appearance alone.

## Edge cases
- No evidence: no score, 0% coverage.
- Exactly 60% coverage: shipped rule only labels scores below 60% provisional; still disclose evidence limitations.
- Critical finding: report separately even when score is high.
- Before/after comparison: equivalent profile, dimensions, conditions and scoring rationale required. If scope changes, present separate scores and avoid causal claims.
- Ratings are expert heuristics, not objective certification. Keep precision modest and explain judgment.
