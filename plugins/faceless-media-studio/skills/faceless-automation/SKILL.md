---
name: faceless-automation
description: Design repeatable AI media workflows and calendars with explicit permissions, human gates, state management and failure recovery.
---

Read [operating rules](references/operating-rules.md) before proceeding. Use them even when called directly, outside the Studio director. When platform policy, licensing or connected tools apply, consult [verification sources](references/verification-sources.md) or [optional tool adapters](references/tool-adapters.md).

# Supervised Automation

## Inputs
Desired workflow, available tools, accounts/scopes, frequency/time zone, budget, content policy constraints and approval preferences.

## Procedure
1. Map manual tasks and promoted candidates for automation; begin with research reminders, draft calendars, asset lists and metrics summaries rather than unsupervised publishing.
2. Define input/output contracts, content IDs, statuses, version fingerprint, prerequisites and a human approval task before paid generation or external actions.
3. Discover actual connected capabilities; use official APIs/integrations only. Provide manual fallbacks when absent; no embedded keys or credentials.
4. Design idempotence keys, retries for definite safe failures, stop on ambiguous success, rate/cost limits, exception queue and audit log.
5. Define schedule/time zone and realistic scope; recurring publishing/spending requires separate explicit authority and platform compliance. Never activate an automation merely by drafting a plan.
6. Dry-run with fictional data; inspect failure cases (missing rights, provider failure, budget overrun, revoked approval, duplicate post) and specify a rollback/stop path.

## Deliverables
Workflow map, approval matrix, state schema, failure handling, test cases, optional automation proposal and explicit activation boundary.

## Stop condition
Do not set up live scheduling, background jobs, paid calls or account changes without explicit user approval and verified tool support.

## Example request
Design a weekly draft-only workflow that researches ideas and prepares scripts but never posts.
