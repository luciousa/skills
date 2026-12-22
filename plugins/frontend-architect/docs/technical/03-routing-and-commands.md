# Routing and command reference

Textual aliases are optional, case shown as shipped. They are not native registered slash commands. Natural language is equally supported. Compose aliases, deduplicate skill selection and use the relevant domains only. Do not assume unlisted aliases are supported; `/SELF-TEST` was suggested as a diagnostic phrase in conversation, but is not in the shipped registry. Ask for diagnostics in natural language instead.

| Alias | Shipped routing |
|---|---|
| `/FRONTEND-ARCHITECT` | orchestrator |
| `/DESIGN` | ui-design |
| `/AUDIT` | frontend-audit |
| `/REDESIGN` | ui-design + frontend-audit |
| `/UX` | ux-engineering |
| `/LAYOUT` | advanced-layout |
| `/WIREFRAME` | ui-design + ux-engineering |
| `/PROTOTYPE` | ui-design + ux-engineering |
| `/DESIGN-SYSTEM` | design-system |
| `/NUXT` | nuxt-architecture |
| `/VUE` | vue-engineering |
| `/CSS` | css-engineering |
| `/MOTION` | motion-design |
| `/CRO` | conversion-optimization |
| `/MARKETING` | landing-page-design + product-led-growth + microcopy as relevant |
| `/SEO` | frontend-seo |
| `/ACCESSIBILITY` | frontend-accessibility |
| `/PERFORMANCE` | frontend-performance |
| `/SECURITY` | frontend-security |
| `/MODERNIZE` | frontend-modernization |
| `/RESEARCH` | frontend-research |
| `/COMPETITIVE-ANALYSIS` | competitive-analysis |
| `/IMPLEMENT` | implementation-engineer |
| `/PROMPT-ARCHITECT` | implementation-engineer |
| `/REVIEW` | frontend-audit + frontend-testing |
| `/DEEP-AUDIT` | frontend-audit plus relevant engineering, quality, UX and business skills |

## Resolution rules
1. Identify user intent, application type, supplied evidence and risk.
2. Interpret explicit aliases as hints; combine them with natural-language constraints.
3. Read routing and contracts, then relevant sibling skills; deduplicate overlapping domains.
4. Verify significant technical decisions and current external claims. Minor scoped tasks need not trigger broad research.
5. Apply approval gates before consequential actions. User scope takes precedence over implied scope, not security boundaries.
6. If a skill cannot be loaded, use its summary and disclose the limitation.
7. Review deliverable against the contract.

## Examples
`/AUDIT /UX /LAYOUT` + screenshot → audit, UX, advanced layout, with visual-only evidence limits.

`/REDESIGN /NUXT /PROMPT-ARCHITECT` + repository context → audit and design, Nuxt architecture and implementation package. Significant redesign remains subject to approval.

`/DEEP-AUDIT` + public URL and code → broad relevant domains, with only authorized accessible resources assessed.

Conflict example: `/IMPLEMENT` with “read-only review” means return a plan, not code modifications. Alias recognition and skill routing are model-mediated and must be tested in the activated host.
