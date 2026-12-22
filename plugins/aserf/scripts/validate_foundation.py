"""Offline Phase 0 design validation only; not ASERF runtime implementation."""
from __future__ import annotations
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
ROOT=Path(__file__).resolve().parents[1]
SCHEMAS=ROOT/'schemas/v1'
CONTRACTS=ROOT/'contracts/v1'
MASTER=ROOT/'docs/architecture/ASERF-Master-Architecture-and-Implementation-Specification-v1.0.md'
MASTER_SHA='b30a68b365de6d35151a5a38c05f8be9d928da3a517ab9e148b0855866496067'
def strict_pairs(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError(f'Duplicate key: {k}')
        result[k]=v
    return result
def load(p):return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=strict_pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
def check(condition,msg):
    if not condition: raise AssertionError(msg)
def refs(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k=='$ref':yield v
            else:yield from refs(v)
    elif isinstance(x,list):
        for v in x:yield from refs(v)
def clean_for_digest(x):
    if isinstance(x,float):raise ValueError('Float in digest subject')
    if isinstance(x,dict):
        for k,v in x.items():
            if not isinstance(k,str):raise ValueError('Non-string key')
            clean_for_digest(v)
    elif isinstance(x,list):
        for v in x:clean_for_digest(v)
    elif not isinstance(x,(str,int,bool,type(None))):raise ValueError('Unsupported type')
def validate():
    schemas={p.stem:load(p) for p in sorted(SCHEMAS.glob('*.json'))}
    check(len(schemas)==34,'Expected 34 record/contract schemas')
    for s in schemas.values():Draft202012Validator.check_schema(s)
    resources=[(s['$id'],Resource.from_contents(s)) for s in schemas.values()]
    check(len(set(k for k,_ in resources))==len(schemas),'Duplicate schema $id')
    registry=Registry().with_resources(resources)
    # Registry has no remote retriever. Resolve every absolute reference and JSON pointer.
    for s in schemas.values():
        for uri in refs(s):registry.resolver().lookup(uri)
    def validator(s):return Draft202012Validator(s,registry=registry,format_checker=FormatChecker())
    pos=neg=0
    for kind in ['positive','negative']:
        for p in sorted((ROOT/'fixtures'/kind).glob('*.json')):
            x=load(p); check(x['expected_valid']==(kind=='positive'),p.name)
            errors=list(validator(schemas[x['schema_name']]).iter_errors(x['data']))
            if kind=='positive':
                if errors:raise AssertionError(f'{p.name}: {errors[0].json_path}: {errors[0].message}')
                pos+=1
            else:
                check(bool(errors),f'Unexpectedly valid negative fixture: {p.name}');neg+=1
    check(pos==33 and neg==20,'Unexpected fixture count')
    # Tool-specific shape checks; request/result fixtures both test a successful evaluation of DENY.
    tools=load(CONTRACTS/'tool-catalog.json')['entries']
    check([e['catalog_id'] for e in tools]==[f'T{i:02}' for i in range(1,53)],'Tool ID sequence')
    tool_by_id={e['id']:e for e in tools};check(len(tool_by_id)==52,'Tool ID uniqueness')
    for e in tools:
        check(e['id']==e['cli'].replace(' ','.'),'CLI/tool name mismatch')
        for k in ['args_schema','success_data_schema']:
            shp=e[k]; Draft202012Validator.check_schema(shp)
            check(shp['additionalProperties'] is False,'Payload shape not closed')
            for uri in refs(shp):registry.resolver().lookup(uri)
    payload_fixtures=load(ROOT/'fixtures/tool-payload-shapes.json')['entries']
    check(len(payload_fixtures)==52 and {x['tool_id'] for x in payload_fixtures}==set(tool_by_id),'Tool fixture coverage')
    payload_positive=payload_negative=0
    for example in payload_fixtures:
        e=tool_by_id[example['tool_id']]
        for field,shape_key in [('args','args_schema'),('success_data','success_data_schema')]:
            v=validator(e[shape_key]);v.validate(example[field]);payload_positive+=1
            check(not v.is_valid({**example[field],'__unknown':True}),example['tool_id']+' unknown field accepted');payload_negative+=1
            if e[shape_key]['required']:
                missing=dict(example[field]);missing.pop(e[shape_key]['required'][0])
                check(not v.is_valid(missing),example['tool_id']+' missing required field accepted');payload_negative+=1
    req=load(ROOT/'fixtures/positive/tool-request.json')['data']; res=load(ROOT/'fixtures/positive/tool-result.json')['data']
    e=tool_by_id[req['tool_id']]
    validator(e['args_schema']).validate(req['args']); validator(e['success_data_schema']).validate(res['data'])
    check(req['request_id']==res['request_id'] and req['tool_id']==res['tool_id'],'Envelope correlation mismatch')
    bad_args={**req['args'],'unknown_argument':'bad'}
    check(not validator(e['args_schema']).is_valid(bad_args),'Unexpectedly valid unknown tool arg')
    missing=dict(req['args']); missing.pop('operation')
    check(not validator(e['args_schema']).is_valid(missing),'Unexpectedly valid missing tool arg')
    check(res['status']=='success' and res['data']['decision']=='deny','Evaluation status conflation')
    skill_entries=load(CONTRACTS/'skill-catalog.json')['entries']
    check([x['catalog_id'] for x in skill_entries]==[f'SK-{i:02}' for i in range(1,35)],'Skill ID sequence')
    skill_ids={x['id'] for x in skill_entries};check(len(skill_ids)==34,'Skill ID uniqueness')
    skill=load(ROOT/'fixtures/positive/skill.json')['data']
    check(skill['id'] in skill_ids and all(i in skill_ids for i in skill['depends_on']),'Skill dependency refs')
    check(all(i in tool_by_id for i in skill['tool_ids']),'Unknown skill tool')
    workflow=load(CONTRACTS/'workflows.json')
    modes=set(schemas['common']['$defs']['mode']['enum']); states=set(schemas['common']['$defs']['state']['enum'])
    check(set(workflow['templates'])==modes,'Mode template mismatch')
    edge_count=0
    for mode,edges in workflow['templates'].items():
        pairs=set()
        for e in edges:
            a,b=e['from'],e['to'];check(a in states and b in states,'Unknown state')
            check(a not in workflow['terminal_states'],'Terminal state reopening')
            check((a,b) not in pairs,'Duplicate edge');pairs.add((a,b));edge_count+=1
            check(e['guards'] and all(g in workflow['guards'] for g in e['guards']),'Missing guard')
            if mode!='IMPLEMENT':check(b!='IMPLEMENTING','Non-IMPLEMENT path into implementation')
            if a=='PAUSED' and b!='CANCELLED':check('G11' in e['guards'],'Resume without guard')
            if b=='COMPLETED':check('G09' in e['guards'],'Completion without guard')
        check(('CREATED','DISCOVERY') in pairs and ('READY_TO_COMPLETE','COMPLETED') in pairs,'Task lifecycle incomplete')
    check(any(e['from']=='APPROVED' and e['to']=='IMPLEMENTING' and 'G05' in e['guards'] for e in workflow['templates']['IMPLEMENT']),'Implementation lacks approval guard')
    errors=load(CONTRACTS/'errors.json')
    check(set(errors['exit_codes'])==set(str(i) for i in range(10)),'Exit codes')
    check(all(v in range(1,10) for v in errors['reason_codes'].values()),'Invalid reason code mapping')
    reqreg=load(CONTRACTS/'requirements-register.json')
    for family,prefix,count,digits in [('functional','FR',50,3),('nonfunctional','NFR',26,3),('acceptance_scenarios','AC',36,2)]:
        check([x['id'] for x in reqreg[family]]==[f'{prefix}-{i:0{digits}}' for i in range(1,count+1)],family+' ID consistency')
    req_ids={x['id'] for k in ['functional','nonfunctional'] for x in reqreg[k]}; ac_ids={x['id'] for x in reqreg['acceptance_scenarios']}
    for item in reqreg['functional']+reqreg['nonfunctional']:
        check(re.fullmatch(r'E\d{2}',item['epic']) is not None,'Unassigned requirement')
        check(bool(item['planned_acceptance_ids']) and set(item['planned_acceptance_ids'])<=ac_ids,'Unknown AC mapping')
        check(item['status']=='planned','Incorrect implementation status')
    for a in reqreg['acceptance_scenarios']:
        check(set(a['explicit_requirement_ids'])<=req_ids,'Unknown requirement ref')
        check(a['status']=='not_run','Incorrect test status')
    check(all((ROOT/'docs/adr'/f'ADR-{i:03}.md').is_file() for i in range(1,19)),'Phase 0 ADR baseline missing')
    check(hashlib.sha256(MASTER.read_bytes()).hexdigest()==MASTER_SHA,'Master snapshot mismatch')
    # Validate the deferred projection only in an in-memory database with synthetic rows.
    ddl=(ROOT/'schemas/sqlite/optional-projection-v1.1.sql').read_text(encoding='utf-8')
    master_sql=re.search(r"^`{3}sql\n(.*?)^`{3}",MASTER.read_text(encoding='utf-8'),re.M|re.S).group(1)
    check(ddl.split("\n",1)[1]==master_sql,'Projection differs from master')
    with sqlite3.connect(":memory:") as db:
        db.executescript(ddl)
        count=db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        check(count==18,'Unexpected optional projection table count')
        for project in ('p1','p2'):
            db.execute("INSERT INTO project VALUES (?,?,?,?,?,?)",(project,project,'root','policy','profile','2026-12-20'))
        db.execute("INSERT INTO task VALUES (?,?,?,?,?,?,?,?,?,?)",('p1','t1','fixture','PLAN_ONLY','CREATED','R1',1,'now','now','task.json'))
        try:db.execute("INSERT INTO snapshot VALUES (?,?,?,?,?,?,?,?,?)",('p2','t1','s1',None,None,'d','bounded','now','snapshot.json'))
        except sqlite3.IntegrityError:pass
        else:raise AssertionError('Cross-project projection FK accepted')
        try:db.execute("INSERT INTO task VALUES (?,?,?,?,?,?,?,?,?,?)",('p1','t2','fixture','INVALID','CREATED','R1',1,'now','now','task.json'))
        except sqlite3.IntegrityError:pass
        else:raise AssertionError('Invalid projection mode accepted')
        check(not db.execute("PRAGMA foreign_key_check").fetchall(),'Projection FK check failed')

    vec=load(ROOT/'fixtures/canonical-digest.json');clean_for_digest(vec['subject'])
    canonical=json.dumps(vec['subject'],sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
    check(canonical.decode('utf-8')==vec['canonical_utf8_text'],'Canonical encoding mismatch')
    check('sha256:'+hashlib.sha256(canonical).hexdigest()==vec['digest'],'Golden digest mismatch')
    try:clean_for_digest({'bad':1.1})
    except ValueError:pass
    else:raise AssertionError('Float validation did not reject')
    try:json.loads('{"a":1,"a":2}',object_pairs_hook=strict_pairs)
    except ValueError:pass
    else:raise AssertionError('Duplicate key validation did not reject')
    # Relative Markdown links in foundation docs. The master itself is a standalone archived document.
    link_count=0
    for p in ROOT.rglob('*.md'):
        if p==MASTER or '.git' in p.parts:continue
        content=p.read_text(encoding='utf-8')
        for dest in re.findall(r'\[[^\]]+\]\(([^)]+)\)',content):
            if '://' in dest or dest.startswith('#'):continue
            check((p.parent/dest.split('#')[0]).exists(),f'Broken link {p.relative_to(ROOT)} -> {dest}')
            link_count+=1
    print('PASS — Phase 0 design validation')
    print(f'Schemas: {len(schemas)} | Positive fixture checks: {pos} | Negative fixture checks: {neg}')
    print(f'Tool payload checks: {payload_positive} positive / {payload_negative} negative')
    print(f'Tool contracts: {len(tools)} | Skill index: {len(skill_entries)} | Workflow modes: {len(modes)} | Edges: {edge_count}')
    print('Requirements: 50 FR / 26 NFR | Acceptance scenarios: 36 (planned, NOT RUN)')
    print('Phase 0 ADRs: 18 preserved | Master SHA-256: verified | Canonical digest golden vector: verified')
    print('Deferred SQLite projection: 18 in-memory tables; cross-project FK and invalid mode rejected')
    print(f'Relative Markdown links checked: {link_count}')
    print('No ASERF runtime, actual authorization, path containment, or host integration tested.')
if __name__=='__main__':
    try:validate()
    except Exception as e:
        print(f'FAIL — {type(e).__name__}: {e}',file=sys.stderr);sys.exit(1)
