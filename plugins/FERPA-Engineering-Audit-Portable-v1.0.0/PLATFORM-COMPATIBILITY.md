# Platform compatibility (documented paths, not end-to-end tested)
As of 2026-12-22, one portable content core; clients vary in runtime, discovery, cloud session access, and admin permissions. Do not assume every client accepts the same plugin ZIP or allows shell, repository access, or third-party deployment.

| Host | Install / setup | How to invoke |
|---|---|---|
| GitHub Copilot coding features | Repository .agents/skills or .github/skills; optionally ~/.copilot/skills or ~/.agents/skills. Supported agent features depend on version/plan. | Ask to use ferpa-audit or use skill picker if available |
| Claude Code | .claude/skills or ~/.claude/skills; alternative from repo run `claude --plugin-dir /absolute/path/to/ferpa-engineering-audit` (portable folder includes .claude-plugin manifest). Do not double install. | /ferpa-audit (standalone), /ferpa-engineering-audit:ferpa-audit (plugin, verify picker) |
| Codex | .agents/skills or ~/.agents/skills; or the private shared OpenAI plugin where available | $ferpa-audit or /skills, verify in current CLI |
| Antigravity | .agents/skills; older .agent/skills supported; remote agent needs committed repo skills or uploaded personal skills in Customizations > Skills | /ferpa-audit or explicit skill name |
| Gemini CLI | .agents/skills or .gemini/skills; user ~/.agents/skills or ~/.gemini/skills | gemini skills list, then ask to use ferpa-audit and approve activation |
| Claude chat | In Plugins/Add/Upload plugin or older Customize > Skills, upload individual skill ZIP, enable code execution only if appropriate and authorized; account/admin availability varies | Ask to use uploaded ferpa-audit |
| ChatGPT | Private shared plugin, enable/use skill selector; custom GPT fallback: paste instructions, attach approved library knowledge files only | @ select skill where supported, or request by name |
| Microsoft Copilot | Microsoft 365 Copilot Agent Builder: Agents > New Agent, configure instructions and approved knowledge files; account/license restrictions. Consumer chat: paste instructions and allowed reference material, no native loader assumed | Ask agent for audit workflow |
| Gemini chat | Personal accounts transitioning from Gems to Skills starting Nov 2026; work/school transition scheduled in 2027. Create manually from instructions or upload/replace folder if available; Gems fallback with Knowledge files; Gemini Enterprise Business edition may allow skill ZIP upload | Invoke skill in chat (UI may expose / or @); explicit name/prompt |

Chat assistants use sanitized materials only; they cannot inspect local repo without an authorized connector/runtime. File upload limits and custom instructions differ; use `chat-assistants/INSTRUCTIONS.md` plus `KNOWLEDGE.md`; if Knowledge upload unavailable, paste applicable excerpts into approved session. For full capability, use a coding assistant with authorized repo access. In work environments obtain tool and model approval first. Do not infer FERPA compliance from local execution or host/provider branding.

## Official platform references
- GitHub Copilot: https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills
- Claude Code Skills: https://code.claude.com/docs/en/skills ; plugins: https://code.claude.com/docs/en/plugins/overview
- OpenAI Codex / ChatGPT: https://developers.openai.com/codex/skills ; custom GPT: https://help.openai.com/en/articles/8554397-creating-and-editing-gpts
- Antigravity: https://antigravity.google/docs/skills/
- Gemini CLI: https://geminicli.com/docs/cli/skills/
- Claude chat: https://support.claude.com/en/articles/12512180-use-skills-in-claude
- Microsoft 365 Copilot: https://support.microsoft.com/en-us/microsoft-365-copilot/build-your-own-agent-with-microsoft-365-copilot
- Gemini Apps transition: https://support.google.com/gemini/answer/18560919 ; Gems: https://support.google.com/gemini/answer/15146780 ; Gemini Enterprise Business: https://support.google.com/g/answer/18067667
