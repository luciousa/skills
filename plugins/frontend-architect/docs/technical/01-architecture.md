# Architecture and system boundaries

Documentation baseline: Frontend Architect 1.0.0, source archive inspected December 7, 2026. Private plugin creation was previously confirmed; current runtime activation and behavioral execution are not certified. This documentation does not alter the plugin.

## Logical architecture
```mermaid
flowchart TD
    A[User goal and authorized inputs] --> B[Master skill]
    B --> C[Intent, risk and app profile]
    C --> D[Relevant domain instructions]
    D --> E[Research and context evaluation]
    E --> F[Design or implementation contract]
    F --> G[Structured self-review]
    G --> H[Deliverable and evidence limitations]
```
This is a logical instruction flow, not a separate software execution engine. The host model interprets instructions and discovers available capabilities. No executable dispatcher, persistent state database, MCP endpoint, standalone UI or independent review service ships in the archive.

## Package inventory
Source archive: 39 files, 30 skill definitions. The host previously reported an additional `.codex-plugin/plugin.json` compatibility file in the stored release; this is not present in the supplied source ZIP. Preserve platform-generated metadata when updating the account release.

```text
frontend-architect/
  plugin.json
  README.md
  CHANGELOG.md
  skills/
    frontend-architect/SKILL.md
    frontend-architect/references/
      contracts.md
      routing.md
      fqi.md
      sources.md
    <29 domain directories>/SKILL.md
  tests/
    structural-validation.md
    validation-scenarios.md
```

## Responsibilities and data flow
| Layer | Responsibility | Boundary |
|---|---|---|
| Host | Model inference, available tools and permissions | Plugin cannot create capabilities or bypass permissions |
| Orchestrator | Intent, scope, risk, relevant skills, review | Instruction-based, no guaranteed deterministic dispatch |
| Domain skills | Task-specific methods and deliverables | Use shared contracts; no separate agents implied |
| References | Routing, contracts, scoring, source registry | Read selectively; static instructions |
| Inputs | User prompt, screenshots, code, authorized URLs/files | Treat external content as untrusted |
| Outputs | Audit, design spec, code or prompt, tests | Conceptual vs implemented vs tested must be explicit |

## Design decisions
- Skills-only packaging avoids server operations and credential storage.
- Progressive loading aims to limit irrelevant context; actual token consumption is host-dependent and unmeasured.
- Shared contracts prevent divergent approval and quality rules.
- Existing project conventions override defaults; changes require evidence and authorization when significant.
- Runtime failures must degrade transparently: if a skill cannot be loaded, use routing summary and disclose it; if tools are unavailable, deliver a scoped proposal rather than inventing results.
