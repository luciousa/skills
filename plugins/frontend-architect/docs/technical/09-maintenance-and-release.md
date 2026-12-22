# Maintenance and release management

## Versioning policy (recommended)
Use SemVer: patch for compatible corrections, minor for additive skills/aliases, major for breaking contract changes. Keep manifest version, documentation baseline, changelog and acceptance fixtures aligned. Maintain a private source repository if desired; no repository has been created by this pack.

## Change workflow
1. Record issue, reproduction and expected behavior.
2. Inspect current stored release and archive; avoid modifying platform-generated metadata blindly.
3. Edit the relevant skill or shared reference; keep YAML names aligned with folders.
4. Update routing, command reference, fixtures and changelog if affected.
5. Run structural checks and review security implications.
6. Build an archive containing exactly one plugin root with `plugin.json` and `skills/`.
7. Obtain approval for account update; use the supported plugin update workflow with the actual current release identity. Do not create a duplicate plugin.
8. Confirm stored version and privacy; retest runtime in a new conversation.
9. Retain the previous release archive and documented rollback plan.

## Example local structural checker
Run from an extracted plugin directory. Python 3 and PyYAML are development tools for this example, not plugin dependencies.
```python
from pathlib import Path
import json, re, yaml
root = Path('.')
m = json.loads((root/'plugin.json').read_text())
assert m['$schema'] == 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
assert re.fullmatch(r'\d+\.\d+\.\d+', m['version'])
assert len(m['extensions']['com.openai']['interface']['shortDescription']) <= 30
skills = list(root.glob('skills/*/SKILL.md'))
assert len(skills) == 30  # update expected count for intentional additions
for f in skills:
    content = f.read_text(encoding='utf-8')
    assert content.startswith('---\n')
    meta = yaml.safe_load(content.split('---', 2)[1])
    assert meta['name'] == f.parent.name and meta['description'].strip()
    for link in re.findall(r'\]\(([^)]+)\)', content):
        if '://' not in link and not link.startswith('#'):
            target = (f.parent / link.split('#')[0]).resolve()
            assert target.is_relative_to(root.resolve()) and target.exists(), (f, link)
assert not any(p.is_symlink() for p in root.rglob('*'))
print('Basic structural checks passed; runtime not tested')
```
This example does not replace full schema validation, ZIP inspection, reference checks across all Markdown, or host acceptance tests.

## Rollback
If a release regresses routing or safety behavior, stop relying on affected workflows, preserve evidence, inspect prior stored release, and use the supported update/release mechanism to restore known-good instructions after approval. Do not promise automatic rollback or public publishing. Reconfirm version, privacy and affected fixtures.
