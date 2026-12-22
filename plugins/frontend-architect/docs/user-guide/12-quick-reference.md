# Quick reference

## Before the request
Select the plugin if available. Supply goal, audience, app type, current stack, sanitized artifacts, constraints and permission scope.

## Choose a workflow
| Goal | Start with |
|---|---|
| Inspect interface | `/AUDIT /UX /LAYOUT` |
| Improve design | `/REDESIGN /DESIGN-SYSTEM` |
| Build frontend | `/NUXT /VUE /IMPLEMENT` |
| Improve conversions | `/CRO /MARKETING` |
| Quality review | `/ACCESSIBILITY /PERFORMANCE /REVIEW` |
| Migration | `/MODERNIZE /PROMPT-ARCHITECT` |
| Full evaluation | `/DEEP-AUDIT` |

## Prompt formula
```text
[Goal and aliases]
Audience / application type: ...
Stack and evidence: ...
Constraints / non-goals: ...
Allowed actions: read-only / scoped implementation
Deliverable: ...
Acceptance criteria: ...
Report evidence, assumptions, limitations and actual test status.
```

## Before accepting output
- Are findings grounded in supplied or verified evidence?
- Is FQI coverage reported and partial assessment labeled?
- Are existing conventions preserved and significant changes gated?
- Are code paths and APIs verified or clearly illustrative?
- Are accessibility, security and performance claims supported?
- Are tests marked passed, failed, not run or not applicable?
- Is the deliverable a concept, plan, working artifact or verified implementation?

Never share secrets. Do not confuse private plugin creation with verified runtime activation.
