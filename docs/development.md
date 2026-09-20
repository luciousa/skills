# Development and operations

## Prerequisites and local work

There is no root package manifest, build system, CI workflow, or dependency lockfile. Edit Markdown and PowerShell directly; Python is only needed to execute fixture tests. PowerShell 7 is recommended for running the installer on Windows.

Start with the contributor rules:

```powershell
Get-Content AGENTS.md
```

Use the repository as the source of truth. A skill change normally affects `skills/<name>/SKILL.md`, and may require its agent profile, source specification, evaluation contract, and fixture evidence to change with it.

## Validation

Run static checks appropriate to the modified files:

```powershell
# From the repository root
$repositoryRoot = (Get-Location).Path

# Validate tracked/untracked diff whitespace when Git can inspect the worktree
git diff --check

# Parse the installer without executing an installation
[void][scriptblock]::Create((Get-Content -Raw (Join-Path $repositoryRoot 'scripts/install-all-skills.ps1')))

# Run one fixture's evidence tests
Set-Location skills/technical-documentation/evals/files/fresh-service
python -m pytest -q
```

From the repository root, preview installer behavior without writes:

```powershell
.\scripts\install-all-skills.ps1 -Scope Project -ProjectRoot (Get-Location).Path -DryRun
```

Fixture tests validate their synthetic application evidence. They do not prove that a skill follows its workflow; review generated documentation or Help output against the associated `expected_output` in `evals.json`.

## Installation safety

The interactive command is:

```powershell
.\scripts\install-all-skills.ps1
```

Use `-DryRun` before writing to another repository or user-level agent configuration. The script skips an existing target by default. Use `-Force` only after reviewing the existing copy; it creates a timestamped backup in `.installer-backups/`. That directory is ignored by Git but is not automatically pruned.

## Security and operational limits

Skills and agent profiles are prompt-level guidance, not permission or security boundaries. Review their contents before global installation, particularly before distributing them to other machines. The installer relies on local executable/configuration detection and does not verify a detected tool's version or whether a target agent supports every skill feature.

No release process, changelog policy, telemetry, deployment target, external service, persistence layer, API, or production runtime is present in repository evidence. If any are introduced, document the corresponding commands, credentials handling, ownership, rollback process, and observability separately.
