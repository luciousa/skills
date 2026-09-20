---
name: technical-documentation
description: Create and maintain evidence-grounded technical documentation for software repositories. Use this skill whenever a user asks for architecture documentation, repository guides, setup or operations documentation, API or data-flow explanations, documentation audits, README improvements, or maintenance of stale developer docs. Inspect the repository before writing, preserve accurate existing content, use Mermaid only when it clarifies a verified relationship, and report uncertainty instead of inventing project facts. This skill is for developer and maintainer documentation, not end-user in-app Help implementation.
compatibility: Requires repository read access and a Markdown-capable workspace. Optional diagram, browser, code-navigation, test, and documentation-validation tools improve verification but are not required.
---

# Technical documentation

Create documentation that lets a technically competent developer understand, run, modify, test, and operate the active project. Treat the repository as the source of truth: documentation should explain the implementation that exists, not the implementation the project might eventually have.

## Scope and boundaries

Before editing, identify the requested documentation scope and the files that may change. Documentation-only is the default: create or modify documentation, indexes, manifests, and diagram sources, but do not silently fix application code, install dependencies, change production data, or alter runtime behavior. If you find a defect, inconsistency, security concern, or missing test, record it as a finding for maintainers.

This skill covers developer-facing documentation. Do not use it to implement contextual in-app Help, route-to-topic resolution, Help drawers, or other product behavior; those require a separate product-specific workflow.

## Workflow

### 1. Discover capabilities and project evidence

1. Inspect the available skills, tools, code navigation, tests, and documentation conventions. Never assume an optional capability exists.
2. Inventory the repository before writing substantive content: source, entry points, modules, services, manifests, dependencies, tests, scripts, schemas, API definitions, infrastructure, CI/CD, existing docs, ADRs, and project metadata.
3. Map the important control, request, event, and data flows. Trace configuration and environment behavior, persistence, external integrations, security-relevant boundaries, runtime/deployment behavior, and extension points.
4. Inspect existing documentation and preserve useful terminology and structure. Prefer targeted updates over a rewrite.

Do not claim a capability from a filename alone. Verify behavior through implementation, tests, configuration, or observable runtime behavior. If sources conflict, prefer current implementation evidence and call out the discrepancy.

### 2. Establish an evidence and coverage ledger

Track, at least informally, each applicable documentation area and its evidence:

| Area | Status | Evidence or gap |
| --- | --- | --- |
| Purpose and capabilities | verified / inferred / missing | source or unresolved question |
| Setup and local development | verified / inferred / missing | commands and prerequisites |
| Architecture and components | verified / inferred / missing | modules and boundaries |
| Workflows and data flows | verified / inferred / missing | entry points and transitions |
| APIs, events, and integrations | verified / inferred / missing | contracts and adapters |
| Configuration and persistence | verified / inferred / missing | keys, schemas, migrations |
| Testing, build, release, and operations | verified / inferred / missing | scripts, pipelines, runtime |
| Security and extension points | verified / inferred / missing | controls and supported seams |

Only document applicable areas. Do not create empty sections to satisfy a checklist. Explicitly report material gaps, inaccessible evidence, or topics that are not applicable.

### 3. Build or update the documentation set

Prefer a structured `docs/` tree over one monolithic file when the project has multiple concerns. Adapt the structure to the repository. Common useful topics include:

- overview and project purpose;
- architecture and component boundaries;
- repository structure;
- setup and local development;
- important workflows and data flows;
- APIs, interfaces, events, and integrations;
- data model and persistence;
- configuration and environment behavior;
- testing;
- build, release, deployment, and operations;
- observability and troubleshooting;
- security considerations;
- extension and customization points;
- glossary.

Maintain a concise root `README.md` that introduces the project and links to deeper documentation when appropriate. Use stable paths, module names, symbols, configuration keys, entry points, and interfaces as evidence. Prefer those references to fragile line-number citations.

Use layered explanations:

1. what the component or concept is;
2. why it exists or matters;
3. how it works in this project;
4. where the reader can verify or safely change it.

Use exact project terminology. Include focused examples, tables, and short code excerpts only when they improve understanding. Do not dump source code or pad the document with generic textbook material.

### 4. Add diagrams only when they clarify

Use Mermaid by default because it is version-control friendly. Add a focused architecture, sequence, data-flow, state, or deployment diagram only when prose would make the relationship harder to understand. Keep names and relationships grounded in repository evidence. If Mermaid validation is unavailable, do not claim it was performed.

### 5. Validate before finishing

Perform a documentation QA pass:

- re-check important claims against implementation evidence;
- verify internal links, navigation, examples, configuration names, and terminology;
- check for duplicated or contradictory explanations;
- confirm every major applicable subsystem, entry point, interface, workflow, configuration surface, persistence or integration boundary, testing approach, and runtime concern is covered or intentionally identified as missing/not applicable;
- verify Mermaid syntax when feasible;
- confirm only documentation-related files changed;
- mark assumptions and unresolved uncertainty explicitly.

For incremental maintenance, compare current implementation with existing docs and update affected topics rather than blindly preserving stale claims. Remove or flag mappings and instructions for deleted or renamed behavior.

### 6. Report completion honestly

Finish with:

- documentation files created or updated;
- major areas covered;
- assumptions made;
- unresolved gaps or blocked verification;
- notable implementation findings for maintainers;
- validation performed and validation not performed.

Do not describe inferred behavior as verified, and do not claim a test, browser check, diagram validation, or tool invocation that did not actually occur.
