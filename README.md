# Personal skills and agents

This repository contains reusable Copilot customizations for personal development workflows. Each package has a portable skill, a thin companion agent, an authoritative source specification, and synthetic evaluations where practical.

## Artifacts

| Artifact | Purpose |
| --- | --- |
| [`skills\technical-documentation\SKILL.md`](skills/technical-documentation/SKILL.md) | Detailed, assistant-neutral documentation workflow |
| [`agents\technical-documenter.agent.md`](agents/technical-documenter.agent.md) | Copilot CLI specialist entry point that loads the skill |
| [`skills\technical-documentation\evals\evals.json`](skills/technical-documentation/evals/evals.json) | Synthetic evaluation prompts and expectations |
| [`.github\instructions\technical-documentation-skill.md`](.github/instructions/technical-documentation-skill.md) | Original source specification |
| [`skills\contextual-help-documentation\SKILL.md`](skills/contextual-help-documentation/SKILL.md) | End-user, page-sensitive Help workflow and delivery-layer guidance |
| [`agents\contextual-help-documenter.agent.md`](agents/contextual-help-documenter.agent.md) | Copilot CLI specialist entry point that loads the contextual Help skill |
| [`skills\contextual-help-documentation\evals\evals.json`](skills/contextual-help-documentation/evals/evals.json) | Synthetic fresh, incremental, and incomplete-evidence Help evaluations |
| [`.github\instructions\contextual-help-documentation-skill.md`](.github/instructions/contextual-help-documentation-skill.md) | Original source specification |

Skills own the detailed methodology. Agents are intentionally thin so each workflow has one maintainable source of truth. Use `technical-documentation` for developer or maintainer documentation; use `contextual-help-documentation` for end-user Help tied to product pages, workflows, roles, or a Help panel.

## Documentation

Start here for project maintenance beyond the quick-start commands in this file:

| Guide | Use it to |
| --- | --- |
| [Architecture](docs/architecture.md) | Understand the authoring sources, portable packages, agent profiles, evaluations, and installer flow. |
| [Development](docs/development.md) | Set up a working copy, validate a change, use the installer safely, and understand known operational limits. |
| [Evaluations](docs/evaluations.md) | Add or run a synthetic skill evaluation without treating fixture tests as skill validation. |

## Install all packages (recommended)

Run the installer from the repository root to discover supported coding agents on the current machine and install every `skills/*/SKILL.md` package. When no scope is supplied, it prompts:

```text
Install all skills [G]lobally or for this [P]roject?
```

| Scope | Destination | Use when |
| --- | --- | --- |
| Global | Detected agents' user-level configuration directories | Skills should be available in every project. |
| Project | Agent-specific configuration folders under `-ProjectRoot` | Skills should apply only to one repository. |

```powershell
# Interactive: asks Global or Project
.\scripts\install-all-skills.ps1

# Preview destinations without changing files
.\scripts\install-all-skills.ps1 -Scope Global -DryRun

# Install into a specific repository and replace existing copies safely
.\scripts\install-all-skills.ps1 -Scope Project -ProjectRoot C:\work\my-app -Force
```

The installer detects GitHub Copilot, Claude Code, Codex, Gemini CLI, and Cursor from either their executable or configuration root. It installs only skill directories containing `SKILL.md`, skips test caches and bytecode, and reports agents without a compatible target. Existing files are skipped by default. `-Force` preserves a timestamped backup in `.installer-backups/` before updating; that directory is ignored by Git.

For Project installs, Cursor receives equivalent agent-requested `.cursor/rules/*.mdc` rules. Cursor's Global user rules live in Cursor settings, so Global mode reports that manual step instead of writing an unsupported file format.

## Manual Copilot installation

The top-level folders are authoring locations; Copilot does not automatically discover them there. To install a skill and its agent for personal Copilot CLI use, substitute the desired pair and copy it only after checking the destinations:

```powershell
$skillName = 'contextual-help-documentation'
$agentName = 'contextual-help-documenter'
$skillSource = (Resolve-Path (Join-Path '.\skills' $skillName)).Path
$agentSource = (Resolve-Path (Join-Path '.\agents' "$agentName.agent.md")).Path
$skillTarget = Join-Path $HOME (Join-Path '.copilot\skills' $skillName)
$agentTarget = Join-Path $HOME (Join-Path '.copilot\agents' "$agentName.agent.md")

if ((Test-Path $skillTarget) -or (Test-Path $agentTarget)) {
    throw 'An existing installation was found. Review it and choose explicitly before replacing anything.'
}

New-Item -ItemType Directory -Force (Split-Path $skillTarget) | Out-Null
New-Item -ItemType Directory -Force (Split-Path $agentTarget) | Out-Null
Copy-Item $skillSource $skillTarget -Recurse
Copy-Item $agentSource $agentTarget
```

These commands are intentionally not part of validation and do not run automatically. If replacing an installation, compare or back it up first and preserve unrelated personal configuration. Restart Copilot CLI after adding a new agent so it is loaded. Select it through `/agent`, explicitly request the agent name, or let Copilot infer it from the task.

You can also install or use the skill without the agent when a task only needs the reusable workflow. The agent does not provide a stronger security boundary; it is a focused entry point.

## Example use

Full pass:

```text
Use the technical-documenter agent to document this repository. Inspect the implementation first, create a useful docs/ set, and report gaps rather than guessing.
```

Targeted maintenance:

```text
Use the technical-documentation skill to update the deployment and configuration docs after the service moved from a local queue to the managed queue adapter. Preserve unrelated documentation and verify every claim against the code.
```

Contextual Help:

```text
Use the contextual-help-documenter agent to inventory every user-facing route, update page-sensitive Help and its manifest, and report unverified permission-gated areas without guessing.
```

## Evaluation

Synthetic fixtures and prompts live under each skill's `evals` directory. Generated runs belong in `skills\<skill-name>-workspace\`, which is ignored. Paired with-skill and without-skill runs should use isolated fixture copies and identical prompts. Review factual accuracy, preservation of valid content, uncertainty reporting, link quality, and the relevant skill boundary; do not treat keyword presence as proof of correctness.
