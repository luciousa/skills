---
name: state-management
description: Design application state and Pinia stores. Use when this domain is materially relevant to a frontend task.
---
# Design application state and Pinia stores

Read [shared contract](../frontend-architect/references/contracts.md) and [source registry](../frontend-architect/references/sources.md) as needed. Apply actual project conventions before defaults.

## Workflow
1. Classify local, shared, URL and server state.
2. define ownership, lifecycle and invalidation.
3. use composables or Pinia only when justified.
4. avoid SSR cross-request leakage.
5. handle concurrency and reset on logout.

## Deliverable
State model, actions, selectors and race-condition tests.

Separate observed, measured, inferred and not assessed evidence. Report blockers and validation actually performed. Escalate significant changes for approval; never invent results.
