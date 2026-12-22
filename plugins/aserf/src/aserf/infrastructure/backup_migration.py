"""Transform v1 metadata backup to a v2 content-addressed envelope, never live state."""
import re
from ..domain.errors import Invalid,Conflict,Integrity,ApprovalRequired
from ..domain.jsoncodec import canonical_bytes,digest,digest_bytes
from ..domain.verification import pending
from .backup import ROOT as BACKUPS,read_copy,valid_ref,valid_file,rows_of,MAX_FILES,MAX_TOTAL,META,BackupReplay
from .active_restore import synthetic_only
from .filesystem import sync_dir,no_link
from .recovery import exists,read_canonical

ROOT=".aserf/runtime/migrations"
REF=re.compile(r"^migration-[a-z0-9][a-z0-9-]{0,47}$")
def target(ref):
    if not isinstance(ref,str) or not REF.fullmatch(ref):raise Invalid("Expected migration- followed by lowercase slug.")
    return ROOT+"/"+ref

def proposed(store,backup,ref,owned=False):
    synthetic_only(store);valid_ref(backup);d=target(ref);g=store.guard
    staged,locked=store._pending()
    if staged or (locked and not owned):raise Conflict("Quiescent journal required.")
    if exists(g,ROOT) and exists(g,d):raise Conflict("Migration target already exists.")
    m,scan,data=read_copy(store,backup,BACKUPS+"/"+backup)
    body={"schema":"aserf.local-backup-envelope/v2","migration_ref":ref,"source_manifest":m,
          "canonical_schema_version":"1.0.0","entry_index":{k:{"blob":digest_bytes(v),"length":len(v)} for k,v in sorted(data.items())},
          "logical_bytes":sum(map(len,data.values()))}
    return body,data

def preview(store,backup,ref):
    body,_=proposed(store,backup,ref)
    return {"manifest":body,"proposal_digest":digest(body),"authority":False,"live_activation":False}

def inspect(store,ref):
    synthetic_only(store);g=store.guard;d=target(ref)
    if set(store._names(d,3))!={"blobs","manifest.json"}:raise Integrity("Incomplete or unexpected migration entries.")
    m=read_canonical(g,d+"/manifest.json",max_bytes=4*1024*1024)
    if set(m)!={"schema","migration_ref","source_manifest","canonical_schema_version","entry_index","logical_bytes","manifest_digest"} or m["schema"]!="aserf.local-backup-envelope/v2" or m["migration_ref"]!=ref or m["canonical_schema_version"]!="1.0.0" or m["manifest_digest"]!=digest({k:v for k,v in m.items() if k!="manifest_digest"}):raise Integrity("Migration envelope invalid.")
    s=m["source_manifest"];idx=m["entry_index"]
    if not isinstance(s,dict) or not isinstance(idx,dict) or len(idx)>MAX_FILES:raise Integrity("Migration bounds invalid.")
    if (s.get("schema")!="aserf.local-backup-manifest/v1" or s.get("project_id")!=store.project.project_id or s.get("root_fingerprint")!=g.fingerprint or s.get("policy_digest")!=store.project.policy_digest or s.get("config_digest")!=store.project.config_digest or s.get("classification")!="INTERNAL" or
        s.get("manifest_digest")!=digest({k:v for k,v in s.items() if k!="manifest_digest"})):raise Integrity("Migration lineage invalid.")
    data={};total=0;names=set()
    from ..domain.context import sensitive_text
    for path,row in idx.items():
        if not valid_file(path) or not isinstance(row,dict) or set(row)!={"blob","length"} or not isinstance(row["blob"],str) or not re.fullmatch(r"sha256:[0-9a-f]{64}",row["blob"]) or type(row["length"]) is not int or not 0<=row["length"]<=4*1024*1024:
            raise Integrity("Invalid migration path or blob ref.")
        name=row["blob"][7:];names.add(name);raw=g.read(d+"/blobs/"+name,max_bytes=4*1024*1024)
        if digest_bytes(raw)!=row["blob"] or len(raw)!=row["length"]:raise Integrity("Migrated blob mismatch.")
        try:txt=raw.decode("utf-8","strict")
        except UnicodeError:raise Integrity("Invalid migrated text.") from None
        if sensitive_text(txt):raise Integrity("Sensitive migrated metadata denied.")
        total+=len(raw)
        if total>MAX_TOTAL:raise Invalid("Migration byte bound exceeded.")
        data[path]=raw
    if set(store._names(d+"/blobs",MAX_FILES))!=names or not META<=data.keys() or rows_of(data)!=s.get("files") or total!=s.get("total_bytes") or total!=m["logical_bytes"]:
        raise Integrity("Migration content/lineage mismatch.")
    if any(data[k]!=g.read(k,max_bytes=4*1024*1024) for k in META):raise Integrity("Migration bootstrap identity mismatch.")
    scan=BackupReplay(store,data)._scan()
    if scan.sequence!=s.get("sequence") or scan.last_commit!=s.get("head_digest") or pending(scan.projection):raise Integrity("Migration replay mismatch.")
    return {"manifest_digest":m["manifest_digest"],"source_manifest_digest":s["manifest_digest"],"source_format":"1","target_format":"2","canonical_schema_version":"1.0.0",
            "transformed":True,"semantic_replay_verified":True,"logical_files":len(data),"physical_blobs":len(names),"head_digest":scan.last_commit,"sequence":scan.sequence,"live_activation":False,"authority":False}

def apply(store,backup,ref,confirmed_digest,confirmed):
    if confirmed is not True:raise ApprovalRequired("Exact migration confirmation required.")
    with store._lock():
        body,data=proposed(store,backup,ref,True);g=store.guard;d=target(ref)
        if digest(body)!=confirmed_digest:raise Conflict("Migration proposal changed.")
        if not exists(g,ROOT):g.mkdir_new(ROOT);sync_dir(g.target(".aserf/runtime"))
        g.mkdir_new(d);g.mkdir_new(d+"/blobs")
        blobs={digest_bytes(v)[7:]:v for v in data.values()}
        for name,raw in sorted(blobs.items()):g.write_new(d+"/blobs/"+name,raw)
        sync_dir(g.target(d+"/blobs"));sync_dir(g.target(d));sync_dir(g.target(ROOT))
        store._hit("backup_migration_before_manifest")
        fresh,_,fresh_data=read_copy(store,backup,BACKUPS+"/"+backup)
        if fresh!=body["source_manifest"] or fresh_data!=data:raise Conflict("Migration source changed.")
        body["manifest_digest"]=digest(body);g.write_new(d+"/manifest.json",canonical_bytes(body));sync_dir(g.target(d));sync_dir(g.target(ROOT))
        return inspect(store,ref)
