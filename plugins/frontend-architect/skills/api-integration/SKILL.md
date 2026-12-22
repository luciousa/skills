---
name: api-integration
description: Integrate typed APIs and authentication. Use when this domain is materially relevant to a frontend task.
---
# Integrate typed APIs and authentication

Read [shared contract](../frontend-architect/references/contracts.md) and [source registry](../frontend-architect/references/sources.md) as needed. Apply actual project conventions before defaults.

## Workflow
1. Inspect verified contracts.
2. define request/response types, errors and cancellation.
3. handle loading, stale data and retries safely.
4. avoid retrying unsafe mutations blindly.
5. enforce authorization server-side.
6. protect credentials and cache boundaries.

## Deliverable
API integration contract, error matrix and tests.

Separate observed, measured, inferred and not assessed evidence. Report blockers and validation actually performed. Escalate significant changes for approval; never invent results.
