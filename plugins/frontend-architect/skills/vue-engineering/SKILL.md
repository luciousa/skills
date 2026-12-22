---
name: vue-engineering
description: Implement Vue 3 and strict TypeScript. Use when this domain is materially relevant to a frontend task.
---
# Implement Vue 3 and strict TypeScript

Read [shared contract](../frontend-architect/references/contracts.md) and [source registry](../frontend-architect/references/sources.md) as needed. Apply actual project conventions before defaults.

## Workflow
1. Inspect component conventions.
2. prefer typed props/emits, Composition API and clear ownership.
3. derive state via computed, avoid unnecessary watchers.
4. handle async cancellation and cleanup.
5. verify SSR safety and component tests.

## Deliverable
Typed component implementation and test cases.

Separate observed, measured, inferred and not assessed evidence. Report blockers and validation actually performed. Escalate significant changes for approval; never invent results.
