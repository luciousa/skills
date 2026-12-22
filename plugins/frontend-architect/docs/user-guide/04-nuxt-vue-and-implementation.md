# Nuxt, Vue and coding assistant workflows

## Architecture request
Provide the actual package manifest, lockfile context, route inventory, API contracts and deployment constraints if available. Ask for route rendering choices, server/client boundaries, state ownership and integration risks. Nuxt 4, Vue 3, strict TypeScript and Tailwind CSS 4 are defaults, not instructions to upgrade an existing application.

```text
/NUXT /VUE /RESEARCH
Review the supplied project manifests and architecture.
Recommend rendering strategy by route, state ownership, composables and API boundaries.
Verify installed versions against official documentation.
Do not introduce dependencies or change files. Identify open questions and risks.
```

## Component request
```text
/VUE /CSS /IMPLEMENT
Create a typed reusable filter toolbar using existing components and tokens.
Support loading, disabled, empty and error states as applicable.
Use typed props/emits and accessible controls. Include relevant tests.
If repository access is unavailable, provide portable example code and state assumptions.
```
Generated code is not automatically installed or tested. Review APIs, integration points and actual tool output before merging.

## Coding assistant handoff
```text
/PROMPT-ARCHITECT /NUXT /IMPLEMENT
Create a downloadable Markdown implementation package for GitHub Copilot CLI.
Goal: [goal]. Preserve [constraints]. Non-goals: [list].
Begin with Phase 00 read-only repository/dependency audit.
Discover relevant available skills and existing components.
Use verified paths only; stop for approval before significant changes.
Include phases, acceptance criteria, tests, rollback and validation reporting.
```
Supported targets: GitHub Copilot CLI, Claude Code, Codex, Google Antigravity, Cursor and framework-neutral specifications. Paste or save the package in the target environment, ensure that agent can inspect the repo, review its Phase 00 findings, then approve only the intended implementation. The plugin does not remotely control those assistants merely by naming them.

## Phase checklist
00 audit; 01 plan and approvals; 02 foundation; 03 implementation; 04 integration; 05 validation; 06 review and rollback notes. Require actual command output or mark tests not run.
