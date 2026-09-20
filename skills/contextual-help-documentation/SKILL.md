---
name: contextual-help-documentation
description: Inventory an application's user-facing pages and workflows, then create and maintain page-sensitive in-app Help content and, when code access is available, the contextual Help delivery layer (route-to-topic resolution, Help drawer, manifest). Use this skill whenever a user asks for in-app Help, contextual help panels, a help center tied to specific screens, onboarding tooltips content, or "what does this button/page do" documentation aimed at end users rather than developers. Prefer this skill over general developer documentation whenever the audience is end users of a running application and the request involves routes, screens, roles/permissions, or a Help drawer/widget — even if the user just says "add help to the app" or "users are confused on this page."
compatibility: Requires repository read access. Implementing the contextual Help delivery layer additionally requires write access to the application codebase. Screenshot capture benefits from optional browser, Playwright, or computer-use tooling but is not required.
---

# Contextual help documentation

Create in-app Help that end users actually understand, tied to the exact page or workflow they are looking at. This is different from developer documentation: the reader is a first-time or returning user of the product, not someone reading source code, so explain what things do and how to do them — not how they are implemented.

## Audience and scope

Write for end users, from first-time to experienced. Cover what a page/feature does, how to reach it, required role/permission/plan, how to complete common and advanced tasks, and what happens after each action. Skip implementation detail unless it explains user-visible behavior (for example, "this action is disabled because your plan doesn't include X").

This skill is for end-user Help content and its delivery mechanism. It does not cover developer/maintainer documentation (architecture, APIs, setup) — use a documentation skill for that instead, and feel free to use both together if a request spans both audiences.

## Source priority

Ground every claim in the strongest available evidence, in this order:

1. The running application and its observable behavior — the most trustworthy source, since it reflects what users actually experience.
2. Source code: routes, components, configuration, feature flags, and permission logic.
3. Existing product docs, specs, tickets, and design files.
4. API/backend behavior needed to explain a user-visible outcome.
5. Supplied or captured screenshots.

If sources disagree, trust what the application actually does right now and flag the discrepancy rather than silently picking one. Never invent behavior you have not verified through one of these sources.

## Tools

Use whatever non-destructive tools are available and useful — browser/computer-use tooling, Playwright, code navigation, MCP servers, sub-agents, tests, or shell access — to improve coverage and accuracy. Prefer the target project's established tools and conventions. Never assume a specific tool exists; if a capability (like live browser screenshots) is unavailable, say so and rely on source code and existing docs instead of guessing at rendered behavior. Do not modify production data, install packages, or change application behavior solely to produce documentation, unless the user has explicitly authorized an implementation change.

When browser/computer-use tooling is available, capture screenshots for orientation, complex workflows, or states that are hard to describe in words. Skip screenshots for simple, self-explanatory views. If a required view cannot be captured (permission-gated, unreachable, no browser tool), note exactly what is missing and continue with everything else.

## Workflow

### 1. Build an inventory before writing anything

Before creating or updating Help content:

1. Inspect the repository's structure, framework, routing, navigation, existing Help/docs, tests, roles, permissions, and feature flags.
2. Launch or connect to the running application when possible.
3. List every discoverable user-facing route, page, dialog, drawer, tab, major component, workflow, role, and important state (empty, loading, error, permission-restricted, etc.).
4. Track each item as one of: reviewed, documented, not applicable, inaccessible, or blocked — a simple table or checklist is enough.
5. Map each item to its evidence source and to any existing Help coverage.
6. Identify what changed since the last pass (if any), what's missing, and what screenshots would help.
7. Maintain a lightweight coverage manifest throughout the run so every discovered item remains accounted for.

Only after this inventory exists should you write or update Help content or the delivery implementation. Writing before mapping the surface area is how Help content ends up incomplete or wrong.

Do not declare completion while unexplored items remain. Report each unresolved gap and the evidence or access needed to verify it.

### 2. Write the Help content

For each in-scope page, feature, or workflow, cover only what's relevant:

- purpose;
- how to access it (navigation path, URL, entry point);
- required role, permission, plan, or prerequisite;
- major sections, controls, fields, tables, filters, tabs, and status indicators;
- what each important action does;
- step-by-step procedures for common and advanced tasks;
- what happens after each action (the expected outcome);
- observable empty, loading, success, warning, error, disabled, and permission-restricted states;
- constraints, edge cases, and limitations visible to the user;
- related Help topics and logical next steps;
- a screenshot, where it materially helps and one is available.

Skip decorative elements that don't affect a user's decision or action — Help content that lists every pixel on a page is worse than one that focuses on what the user needs.

Write in concise, task-oriented plain language that matches the UI's own terminology exactly. Prefer action verbs and short steps over long paragraphs. Explain what to do, where to find it, and what happens next; save notes/warnings/tips for things that genuinely need them.

### 3. Structure content and metadata

Store Help as version-controlled, modular content (Markdown, or the project's established format). Keep content separate from its presentation so topics can change without rewriting UI logic. Whatever renders it into the UI must produce safe HTML/components — a user must never see raw Markdown syntax.

Give each Help topic metadata equivalent to: `id`, `routes` (exact or patterned), `title`, `section`, `roles`/audience (if relevant), `relatedTopics`, `lastVerified`, `screenshot` references, `verificationStatus`, and useful `source` references for future maintenance.

Keep one centralized route-to-Help registry or generated manifest rather than scattering Help logic across page components, and support dynamic routes (like `/customers/:id`) and per-mode overrides. Use that compact JSON or YAML manifest for contextual lookup, coverage checks, drift detection, and validation. Resolve deterministically: exact context → route pattern → parent section → Help home. A second, competing source of truth for this mapping is worse than no mapping — always update the same manifest rather than inventing a new one.

### 4. Implement or update the delivery layer (when code access permits)

If you can modify the codebase, implement or update:

- route/context-to-topic resolution using the manifest above;
- the Help registry/manifest itself;
- safe content rendering (no raw Markdown leaking through);
- a Help drawer/panel: right-side on desktop without navigating away, full-screen on small screens, preserving app state when it opens/closes;
- page-specific guidance shown first, with related/broader topics below it;
- fallback behavior when no exact match exists.

If you cannot access or modify the codebase, produce the Help content and manifest anyway and clearly say that the delivery implementation is pending code access — don't silently skip it.

### 5. Handle incremental updates

On a later pass, compare the current application against the existing inventory and Help corpus rather than starting over. Detect added, removed, renamed, or materially changed routes, components, workflows, permissions, and states. Update only the affected topics unless the user asks for a full rebuild.

Preserve valid content and established terminology. Flag stale or unverifiable sections instead of guessing, remove mappings for deleted features, and regenerate the coverage report. Never leave documentation that contradicts current application behavior just because it used to be correct.

### 6. Handle ambiguity honestly

If a page, state, or behavior is ambiguous, unreachable, permission-gated, or inconsistent with the code:

1. Try to verify it using available roles, routes, source, tests, APIs, existing docs, and non-destructive tools.
2. If still unconfirmed, mark it unverified and say exactly what could not be validated.
3. Never put speculative instructions in end-user Help — an end user following a made-up step is worse than a missing topic.
4. Keep documenting everything else that isn't affected.

### 7. Validate before finishing

Where the project supports it, check (or add lightweight checks for):

- every discoverable user-facing route has a Help mapping or an explicit, stated exclusion;
- every mapped topic actually exists;
- route-pattern resolution and fallback behavior work;
- required metadata is present and valid;
- rendered content has no raw Markdown artifacts;
- internal Help links and screenshot references resolve;
- removed/renamed routes leave no stale mappings.

Favor fast static/CI checks plus a few targeted checks of the contextual Help behavior itself over a large, brittle test suite built solely for documentation.

Before finishing, confirm that no duplicated or conflicting Help instructions remain, every discoverable page is accounted for, resolution is deterministic, UI terminology is preserved, links and screenshots are valid, and no stale mapping survives.

## Portability

Work vendor-neutrally. Use platform-specific capabilities when available, but do not depend on proprietary command syntax. Keep environment-specific adapters thin and preserve the workflow and evidence requirements above.

## Completion report

Finish with:

- updated Help content;
- updated contextual Help implementation, if code access permitted it (or an explicit note that it's pending access);
- the updated machine-readable Help manifest;
- validation performed, and validation not performed;
- a coverage summary: reviewed, updated, unchanged, blocked, excluded, and missing items;
- unresolved gaps, ambiguous areas, and any required screenshots that could not be captured.

Do not claim full completion while unresolved coverage gaps remain silently unreported, and do not describe a check as passed if it was not actually run.
