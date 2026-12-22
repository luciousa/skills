# Phase 4 verification profile scope

The approved profile catalog remains unchanged. Generic-only new projects may explicitly opt into the fixed synthetic.equal check. The following are proposed future profile discovery clues, not auto-discovery, verified profiles, catalog executable commands or authority:

| Profile | Candidate evidence to discover under approved scope | Future named verification family (not executable) |
|---|---|---|
| generic | explicit registered root and tracked fixture | isolated synthetic.equal (implemented, opt-in only) |
| dotnet | .sln/.slnx, .csproj, global.json | scoped restore-free build/test after isolation, dependency/SDK and network policy review |
| nuxt | nuxt.config.ts, package.json, lockfile | offline typecheck/lint/test/build after dependency/scripts review |
| sql-server | .sql, migration project, schema docs | static schema/migration analysis; no live database |
| postgresql | migration scripts, schema docs | static migration/DDL validation; no live database |

No command is suggested as implicitly authorized. Full portable target-profile detection, safe named commands and execution isolation are deferred. See docs/planning/PHASE-4-GATE.md.
