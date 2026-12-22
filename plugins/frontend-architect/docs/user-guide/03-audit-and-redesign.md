# Audit and redesign a page

## Workflow A: screenshot review
1. Attach desktop and mobile screenshots if available. Identify the task, viewport, audience and current pain points.
2. Ask for read-only audit, evidence, severity and practical improvements.
3. Review the FQI coverage; screenshot-only reviews cannot establish actual rendering speed, keyboard behavior, code structure or conversion rates.
4. Select remediation priorities. Request a design concept for significant visual changes.
5. Approve implementation separately and provide repository context if code is required.

```text
/AUDIT /UX /LAYOUT
Assess this page against its primary task: [task].
Use the [enterprise/SaaS/marketing/consumer] profile.
Identify issues by location, severity, evidence, impact, effort and verification.
Preserve the current design system. Do not edit anything.
```

## Workflow B: redesign
```text
/REDESIGN /DESIGN-SYSTEM /UX
Propose a modern, accessible redesign of the supplied page.
Preserve routes, business rules and current components where practical.
Provide a layout specification, hierarchy, responsive behavior, states and rationale.
If a visual concept can be generated, label it as a concept; do not implement yet.
```
Check hierarchy, content density, navigation, interactions, keyboard focus, loading/error/empty states and mobile behavior. Ask for alternatives only if tradeoffs are meaningful. A screenshot or concept is not a functional prototype; request working behavior and validation explicitly when needed.

## Example decision
A screenshot shows duplicate action rows and unclear grouping. Ask for a consolidated toolbar proposal, not an entire app rewrite. Validate with actual users or representative task tests before claiming improved completion time.
