# Design systems, accessibility and frontend quality

## Design system
```text
/DESIGN-SYSTEM /CSS
Inventory the supplied tokens and reusable components.
Propose semantic tokens, component variants, interaction states, theme mappings,
usage guidelines and an incremental adoption plan. Preserve existing APIs.
```
Include semantic colors, typography, spacing, focus, disabled and error states, responsive behavior, and theme/locale considerations. Request actual source or design assets to avoid inventing dimensions.

## Accessibility
```text
/ACCESSIBILITY /REVIEW
Evaluate against WCAG 2.2 AA where evidence permits.
Separate visual observations from automated and manual tests.
Check keyboard navigation, focus, semantics, accessible names, contrast,
reflow and reduced-motion behavior. Report untested criteria.
```
Automated checks do not establish full conformance. Test keyboard, assistive technology and representative flows with actual runtime access.

## Performance
```text
/PERFORMANCE /NUXT
Use the supplied performance trace and project context to identify bottlenecks.
Separate field and lab data, consider LCP/INP/CLS where applicable,
and define context-specific budgets and a repeatable measurement plan.
```
Without measured data, ask for diagnostics or proposed instrumentation rather than fabricated metrics. Compare results under equivalent conditions.

## Quality gates
For code changes request type checking, lint, relevant unit/component/integration/E2E tests, visual regression, responsive and cross-browser testing, keyboard/screen reader, performance and dependency/security checks as appropriate. Ask which were actually run and for evidence. Critical failures should block release until resolved or explicitly addressed.
