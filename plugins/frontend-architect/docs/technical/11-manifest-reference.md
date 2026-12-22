# Manifest reference

Actual manifest from supplied ZIP:
```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
  "name": "frontend-architect",
  "version": "1.0.0",
  "description": "Research-driven frontend architecture, UI/UX, Nuxt and Vue engineering, marketing and quality audits.",
  "extensions": {
    "com.openai": {
      "interface": {
        "displayName": "Frontend Architect",
        "shortDescription": "Frontend design & engineering",
        "longDescription": "Modular frontend architecture, design, UX, Nuxt/Vue implementation, growth and quality evaluation.",
        "category": "Productivity",
        "capabilities": [],
        "defaultPrompt": "Audit or design a frontend using evidence-based engineering and UX practices."
      }
    }
  }
}
```

| Field | Meaning |
|---|---|
| `$schema` | Agent Plugins 1.0 manifest schema identifier |
| `name` | Stable package identity |
| `version` | Release version |
| `description` | Plugin purpose |
| `extensions.com.openai.interface` | Host listing/presentation metadata |
| `capabilities: []` | No declared additional interface capabilities |
| `defaultPrompt` | Suggested workflow entry point |

Skills are located by the portable directory convention. No `mcp.json` or external application binding is present. Private discoverability is account release metadata, not a field inferred from this source manifest. Previously stored release included a host compatibility manifest; do not assume the source and ingested archive are byte-identical.
