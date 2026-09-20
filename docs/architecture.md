# Architecture

## Purpose

This repository is an authoring and distribution source for reusable coding-agent workflows. It currently ships two packages:

- `technical-documentation`: developer and maintainer documentation, with documentation-only changes as its default boundary.
- `contextual-help-documentation`: end-user, route-sensitive Help content and, when explicitly in scope, its delivery layer.

Each package's `SKILL.md` is the portable source of truth. The files in `.github/instructions/` are the original specifications; `agents/*.agent.md` are deliberately thin Copilot-oriented entry points that instruct an agent to load the corresponding skill.

```mermaid
flowchart LR
  Specs[.github/instructions] --> Skills[skills/<name>/SKILL.md]
  Skills --> Evals[skills/<name>/evals]
  Skills --> Installer[scripts/install-all-skills.ps1]
  Agents[agents/*.agent.md] --> Installer
  Installer --> Targets[Detected agent configuration]
```

The diagram reflects the repository layout and installer inputs. It does not imply that source specifications are regenerated automatically: no generation command exists in this repository.

## Components and boundaries

| Path | Responsibility |
| --- | --- |
| `skills/<name>/SKILL.md` | Workflow, boundaries, evidence standard, and completion criteria. Must keep YAML front matter with `name` and `description`. |
| `agents/*.agent.md` | Optional agent profiles; keep methodology in the linked skill instead of duplicating it. |
| `skills/<name>/evals/evals.json` | Machine-readable prompts, expected outcomes, and fixture locations. |
| `skills/<name>/evals/files/` | Small synthetic repositories that provide evidence for an evaluation. |
| `scripts/install-all-skills.ps1` | Finds valid direct child skills and detected agent installations, then installs adapted copies. |
| `.github/instructions/` | Human-maintained source requirements for the two current workflows. |

## Installation flow

`install-all-skills.ps1` first resolves `Global` or `Project` scope (prompting if omitted), validates each `SKILL.md` front matter header, and detects agents from an executable or a user configuration root. It then copies skill directories and, where supported, `*.agent.md` profiles. The currently encoded adapters are GitHub Copilot, Claude Code, Codex, Gemini CLI, and Cursor.

For Cursor Project installs, the script converts each skill body into `.cursor/rules/<skill>.mdc` with `alwaysApply: false`; it does not create a Cursor Global rules file. Existing destinations are skipped unless `-Force` is supplied. Forced updates first copy the destination under `.installer-backups/<timestamp>/` at the repository root (Global) or project root (Project).

The installer intentionally excludes Python bytecode and cache directories. It has no network, package-install, runtime-service, or deployment behavior.
