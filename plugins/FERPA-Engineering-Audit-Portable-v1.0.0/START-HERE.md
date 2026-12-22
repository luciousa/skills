# FERPA Engineering Audit v1.0.0
**Independent student privacy engineering toolkit** — 18 portable Agent Skills, 28 control areas, offline triage helper, report templates, test scenarios and cross-platform guides. Research baseline: December 22, 2026. Author: Lucio A. Da Silva.

## 1. Choose the installation
- **ChatGPT / Codex shared plugin:** Open the private FERPA Engineering Audit plugin in your ChatGPT account; enable/install it if offered. For local Codex CLI/IDE use the repository skills installation below. The separate OpenAI-only plugin ZIP is also supplied.
- **GitHub Copilot, Codex, Antigravity, Gemini CLI:** copy the canonical skill directories into a repository's `.agents/skills/` (shared location). Or use platform-specific installer options. Claude Code uses `.claude/skills/` or the local plugin.
- **Claude web:** individual skill ZIP files in `chat-skill-zips/`; start with ferpa-audit.
- **Gemini web:** import/create skill(s) where available, or use Gem/skill instructions and knowledge documents in `chat-assistants/`.
- **Microsoft Copilot (non-GitHub):** use `chat-assistants/INSTRUCTIONS.md` in a Microsoft 365 Copilot Agent Builder agent where enabled, or paste it in chat. No universal consumer Copilot ZIP loader is assumed.
- **ChatGPT custom GPT fallback:** use the same instructions and knowledge files; private plugin is preferable where available.

## 2. Install coding skills (Windows, macOS, Linux)
Extract distribution. From its folder (Python 3.9+):
```powershell
python install_skills.py --platform shared --repo "D:\dev\YourRepository"
python install_skills.py --platform shared --repo "D:\dev\YourRepository" --apply
python install_skills.py --platform claude-code --repo "D:\dev\YourRepository" --apply
```
The first line is a dry run. Use appropriate actual repo path, not the example. The third line adds separate Claude Code skills if desired. No overwrite allowed; inspect existing paths and merge/update manually. Do not install both separate and shared copies in one host when it discovers both; avoid duplicate names. On Linux/macOS replace path with /path/to/repository. Personal installation: `python install_skills.py --platform codex --personal` then add `--apply`; applies to every project on that machine, not necessarily remote sessions. Use project install for shared repository rules after team approval.

Without Python, copy all 18 **directories** under `ferpa-engineering-audit/skills/` (not only SKILL.md) into the target location; preserve relative references and scripts.

## 3. First audit prompt
> Use ferpa-audit on this authorized, sanitized repository. Start in read-only planning mode. First establish institution/vendor roles, applicability, records, data flows, disclosure bases and current sources. Then inspect the existing source code, authorization, exports, vendors, AI, governance and tests. Produce a control matrix with evidence, path:line citations and status, prioritized remediation with acceptance tests, unknowns and owner sign-offs. Do not alter source, execute live requests, open production records, or transmit any sensitive data. Ask before running local tests or proposing implementation.

Exact syntax varies; explicitly mention skill name if slash notation fails. Start at repository root, reload host and confirm discovery. If context cannot access repository, provide only approved sanitized code excerpts and request a scoped review, not full compliance assurance.

## 4. Run scanner (optional)
```powershell
python ferpa-engineering-audit/skills/ferpa-audit/scripts/ferpa_triage.py "D:\dev\SanitizedSource" --acknowledge-sanitized
python -m unittest discover -s ferpa-engineering-audit/skills/ferpa-audit/scripts -v
```
The scanner is intentionally limited: read-only, offline, standard library, locations only, no raw matches. It skips common sensitive/data paths, hidden directories, binary/large files and unsupported types; manually review omitted sanitized source/config. It does not compute FERPA pass/fail. Inspect actual code paths and tests with privacy/legal approval for scope. Redirect output to an approved restricted location only. Never run it against production data or unapproved repositories.

## 5. Read USER-HANDBOOK.md
Includes platform differences, workflow, control status, skills, prompts, source links, verification and limitations.
