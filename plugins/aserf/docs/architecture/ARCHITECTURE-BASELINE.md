# Architecture baseline — Phase 0

Status: **design accepted for Phase 1 planning; implementation not authorized by this record alone.** Source of intent: approved master specification version 1.0.0 (2026-12-20). See ADRs for concrete choices. This file and normative catalogs resolve ambiguity in the specification; where a material contradiction emerges, stop and record a decision rather than silently overruling it.

## Product boundary

ASERF is an independent local-first *mediator and evidence system*, not a universal sandbox, autonomous deployer, AI service or enterprise IAM system. Each consumer project has separate project identity, state, policy, approvals, memory and evidence. The runtime may observe/change only explicitly authorized project resources. No application source is part of this repository.

```mermaid
flowchart LR
  H[Human or assistant host] --> A[Generic or host adapter]
  A --> CLI[CLI request boundary]
  CLI --> APP[Application services]
  APP --> POLICY[Policy and workflow guards]
  APP --> PORTS[Typed ports]
  PORTS --> STATE[Canonical project state]
  PORTS --> GIT[Git and file observation]
  PORTS --> PROC[Cataloged process runner]
  APP --> REP[Reports / context]
  POLICY --> PORTS
```

Core never depends on host-specific SDKs; adapter does not decide authorization. An observed host edit outside ASERF cannot be prevented by core; later scope checks must detect and accurately describe visibility limits. Process execution may run untrusted project code despite safe argv; OS/network isolation must be separately arranged and tested.

## Proposed package boundaries (Phase 1+)

```text
src/aserf/
  domain/           immutable record DTOs, enums, invariants, errors
  ports/            state, process, repository, clock, adapter, policy interfaces
  application/      services and use cases
  workflow/         templates and transition evaluation
  policy/           path/scope/operation/authority evaluation
  infrastructure/   local storage, locks, Git, bounded observation, process
  skills/           manifest / context resolution
  reporting/        structured and human-readable report projection
  cli.py            request parsing, rendering, exit mapping
```

Dependency direction: CLI -> application -> domain/ports; infrastructure implements ports; policy/workflow depend on the domain and approved config, no dependency on adapters; skills/profile metadata can request capability, not bypass it. Distribute schema/resources consistently from one source (build-time resource copying or package data arrangement to be implemented in Phase 1; no divergent copies).

## Implementation units and defensive boundaries

| Unit | Responsibility | Must not do |
|---|---|---|
| CLI admission | Validate request envelope, actor source, project mapping, catalog, typed args | Accept self-claimed approval, direct arbitrary shell |
| Policy | Evaluate locked deny, mode, scope, risk, catalog, approval, data classification | Treat lower-layer permissions as override |
| Workflow | Validate mode-specific transition, revision, guard receipts | Advance on model confidence |
| State | Commit validated project-local records/transaction manifest; check locks/revisions | Partial valid-looking state or primary dual write |
| Observation | Bounded repo data collection and provenance | Unbounded secret scan/export or infer edit authorship |
| Process | Approved argv, execution intent, result and outcome | Promise network sandboxing without isolation |
| Context | Minimal classified data and omitted-source manifest | Promote memory inference to fact |
| Adapter | Translate supported transport/rendering | Invent provider capabilities |
| Reporting | Derive output from records/digests | Rewrite evidence or conceal limitations |

## Canonical state mechanics

- One project-specific canonical filesystem state; derived reports and optional SQLite index are rebuildable.
- Immutable record revisions; optimistic revision for mutations; project locks plus pre-execution checks.
- Transaction staging and verified commit marker, same filesystem. Readers ignore uncommitted entries. Pending external processes are reconciled, not rerun automatically.
- A project ID is bound to canonical root/worktree identity, not folder name; cross-project references forbidden. Bootstrap may accept an explicitly supplied root; canonical project config stores fingerprint, not unnecessary absolute path exports.
- The exact crash/atomicity implementation and supported filesystem semantics are Phase 1 engineering work and acceptance tests. Network shares not supported until validated.

## Versioning

The Phase 0 contract snapshot uses schema major `v1`, schema version `1.0.0`, and separate record revision. Skill/profile/adapter/product versions evolve separately. See CONTRACTS.md and ADR-014. Any published field/enum/meaning change must follow compatibility governance.
