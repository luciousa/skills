# ASERF — Start here

**You want the plugin.** The skills pack is the primary product. The Python engine is an optional, separate development artifact. You do not need Python, an MCP server, API key, cloud account, database or another AI subscription just to install the skills. Your existing coding assistant (and its normal account/permissions) is required.

## 1. What to open

- The full user handbook explains the original project, purpose, operation, every skill, prompt examples and engine limits.
- plugins/aserf/ is the actual plugin root. It contains three manifests, 35 skill directories (34 adapted specialists and the orchestrator), and the skill inventory.
- The extracted outer directory is the **local marketplace root**. Keep its hidden marketplace directories.
- optional-python-engine/ contains the previous exact private v0.6.0 release, unchanged. Ignore it initially.
- design-reference/ contains prior normative definitions and original master design; not installable skills.
- validation/ contains structural checks and the Codex local install smoke evidence.

## 2. Choose ONE installation method per host

A. Claude Code (quick session test; start from a new disposable repository):

    claude --plugin-dir "C:\ASERF\ASERF-Agent-Skills-1.0.0\plugins\aserf"

Inside Claude Code type /aserf:aserf and append your task. Alternatively register the outer local marketplace with Claude's plugin marketplace controls, install aserf@aserf-local, and verify through /plugin. Use the quick session command above first.

B. Codex CLI (locally tested with 0.172.0-alpha.2, isolated config):

    codex plugin marketplace add "C:\ASERF\ASERF-Agent-Skills-1.0.0"
    codex plugin add aserf@aserf-local
    codex plugin list --marketplace aserf-local
    codex

Choose the ASERF skill from the skill picker, or tell the assistant "Use the aserf skill". If your version does not offer these plugin commands, use the documented .agents/skills/ copy method in the handbook and start a new session. The $ prefix can explicitly select skills where supported; use the actual picker label if namespaced.

C. GitHub Copilot CLI (documented layout; host wasn't available for execution here):

    copilot plugin marketplace add "C:\ASERF\ASERF-Agent-Skills-1.0.0"
    copilot plugin install aserf@aserf-local
    copilot plugin list
    copilot

Inside Copilot, /skills list and /skills get aserf (select actual namespaced name if shown), then ask "Use the /aserf skill". If your organization blocks local marketplaces, use repository-local .github/skills or .agents/skills only if that organizational policy permits. Do not bypass the policy.

Replace Windows example paths with your actual extracted location; on Linux/macOS use /home/... or /Users/... paths. This package does not change your accounts or existing settings automatically. Do not install twice via plugin and folder copy in the same host.

## 3. First prompt (safe and immediately useful)

    Use ASERF in PLAN_ONLY mode. Inspect this disposable project,
    review its repository instructions and actual code, and produce
    a scoped plan for a read-only API endpoint and tests.
    Do not modify any files, install packages, or run commands
    with side effects. Show requirements, risk, affected paths,
    approval boundaries, verification commands and rollback.
    Stop after delivering the plan.

When satisfied, approve the exact plan/scope and ask for implementation in the same scratch project. Use aserf-review and aserf-complete to check the actual changes, evidence, and criteria. Host permissions still apply. This pack is instructions, not a sandbox.

## 4. Validation and limitations

Codex local marketplace add, plugin install and listing succeeded, with 35 skill definitions in the installed cache. No model invocation was run; skill behavior still needs a real local pilot. Claude Code and Copilot manifests/folders follow documented formats, but those host programs were absent in the build environment. Windows/macOS host execution not tested. No publication/license decision, no real or CCPS repositories used. The engine stays synthetic-only; installing the plugin does not make its Python runtime production-ready.

Codex plugin removal and marketplace deregistration were also tested successfully in the isolated configuration.
