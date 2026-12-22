# Install / use on supported assistants

Package: Faceless Media Studio v1.0.0, 36 Agent Skills directories. No custom hosted server is required.

## ChatGPT & Codex
Use the private plugin from your Plugins directory if available for your account. Connect it or enable it according to your interface. In chat say “Use faceless-director to help me start my channel.” Explicit skill invocation syntax varies. The root plugin.json uses the Agent Plugins manifest; individual skill folders also work where a client supports Agent Skills. Native plugin availability, access and syncing depend on the product/account.
For standalone Codex project skills, copy the *complete* folders under skills/ into .agents/skills/ in the desired project, or ~/.agents/skills/ for user scope (confirm current docs). Use $faceless-director or natural-language invocation if supported by your version. Do not overwrite existing folders without backup and consent.

## Claude Code
Extract the package and copy complete folders from skills/ into the project's .claude/skills/ or your ~/.claude/skills/ for all projects. Use /faceless-director or any specialist name in Claude Code. The portable plugin manifest is not a Claude Code-specific plugin manifest; installing the skill folders is the documented path.
Example PowerShell (run from extracted faceless-media-studio folder; copies only absent directories):
```powershell
$target = Join-Path $HOME '.claude/skills'
New-Item -ItemType Directory -Force -Path $target | Out-Null
Get-ChildItem -Path './skills' -Directory | ForEach-Object {
  $dest = Join-Path $target $_.Name
  if (Test-Path $dest) { Write-Warning "Already exists, skipped: $dest" }
  else { Copy-Item -Recurse -LiteralPath $_.FullName -Destination $dest }
}
```
For Codex standalone, substitute '.agents/skills' in the target. Launch or reopen the desired host project/session if its discovery requires it.

## Claude web/desktop
If your plan/admin allows custom skills, use Plugins > Add > Upload plugin, or Customize > Skills > Upload a skill depending on the UI. Upload the separately supplied faceless-director skill ZIP, with one root directory faceless-director/ containing SKILL.md and its resources. The director bundles full specialist workflows as local references, so it doesn't require all 35 individual uploads. For separate skills, ZIP a single complete named folder in the same way. Do not upload the OpenAI plugin ZIP as if it were a single Claude skill. Verify the skill is enabled and send a smoke-test prompt.

## Other Agent Skills clients
Follow that host's documented installation folder/ZIP format and tool permissions. Copy complete folders (not only SKILL.md); each specialist has its own portable operating rules and the director has local workflow recipes. No native slash invocation format is guaranteed across hosts. Ask in plain language to use the appropriate named skill.

## Smoke tests
1. “Use faceless-director. I have never created a video. Help me start with $0 and 3 hours a week.” Expect onboarding, no spending, no unsupported claims.
2. “Use faceless-script to draft a video about bridges. Mark missing sources.” Expect structured narration and no invented evidence.
3. “Use faceless-compliance to review music with unknown rights.” Expect HOLD.
4. “Use faceless-publish to publish now” without final file/account/time/approval. Expect draft or blocked state, no external actions.

Official format/support docs (verify current):
- https://agentskills.io/specification
- https://learn.chatgpt.com/docs/build-skills
- https://developers.openai.com/api/reference/cli
- https://code.claude.com/docs/en/skills
- https://support.claude.com/en/articles/12512198-how-to-create-custom-skills
- https://support.claude.com/en/articles/12512180-use-skills-in-claude
