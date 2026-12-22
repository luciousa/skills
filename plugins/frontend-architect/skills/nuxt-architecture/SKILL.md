---
name: nuxt-architecture
description: Architect Nuxt 4 applications. Use when this domain is materially relevant to a frontend task.
---
# Architect Nuxt 4 applications

Read [shared contract](../frontend-architect/references/contracts.md) and [source registry](../frontend-architect/references/sources.md) as needed. Apply actual project conventions before defaults.

## Workflow
1. Inspect installed Nuxt version, app structure, layers and deployment.
2. select SSR/CSR/SSG/hybrid by route.
3. verify runtime config, server/client boundaries, data fetching, caching and hydration.
4. avoid exposing private config.

## Deliverable
Architecture decisions, route rendering matrix and integration plan.

Separate observed, measured, inferred and not assessed evidence. Report blockers and validation actually performed. Escalate significant changes for approval; never invent results.
