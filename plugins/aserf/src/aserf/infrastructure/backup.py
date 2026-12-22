"""Private bounded physical metadata backup + read-only restore preview.
No active journal replacement or cross-root identity migration.
"""
from __future__ import annotations
import re,os
from pathlib import PurePosixPath
from ..application.project import CONFIG,POLICY,MARKER,IGNORE
from ..domain.errors import AserfError,Invalid,Denied,Integrity,Conflict,ApprovalRequired
from ..domain.jsoncodec import canonical_bytes,loads,digest,digest_bytes
from ..domain.context import sensitive_text
from ..domain.verification import pending
from .governance_store import GovernanceStore
from .state import COMMITS,COMMIT_NAME
from .filesystem import no_link,sync_dir
from .recovery import exists,read_canonical

ROOT=".aserf/runtime/backups"
REF=re.compile(r"^backup-[a-z0-9][a-z0-9-]{0,47}$")
MAX_FILES=2000
MAX_TOTAL=16*1024*1024
META={CONFIG,POLICY,MARKER,IGNORE}
COMMIT_FILE=re.compile(r"^(?:draft|operation|record-0[0-9]|event|idempotency|manifest)\.json$")

def valid_ref(ref):
    if not isinstance(ref,str) or not REF.fullmatch(ref):raise Invalid("Backup ref must be backup- followed by a short lowercase slug.")
def valid_file(path):
    if not isinstance(path,str):return False
    if path in META:return True
    if not path.startswith(COMMITS+"/"):return False
    parts=path[len(COMMITS)+1:].split("/")
    return len(parts)==2 and COMMIT_NAME.fullmatch(parts[0]) is not None and COMMIT_FILE.fullmatch(parts[1]) is not None
def rows_of(data):
    return [{"path":k,"digest":digest_bytes(v),"size_bytes":len(v)} for k,v in sorted(data.items())]
def bounded_read(store,path):
    if not valid_file(path):raise Denied("Backup source is outside approved metadata file set.")
    raw=store.guard.read(path,max_bytes=4*1024*1024)
    try:text=raw.decode("utf-8","strict")
    except UnicodeError:raise Denied("Non-text metadata backup denied.") from None
    if sensitive_text(text):raise Denied("Possible sensitive metadata; backup denied.","DATA_CLASSIFICATION_DENIED")
    return raw
def source_capture(store,ref,*,owned_lock=False):
    valid_ref(ref);scan=store._scan();staged,locked=store._pending()
    if staged or (locked and not owned_lock) or pending(scan.projection):raise Conflict("Backup requires a consistent quiescent journal and no pending invocation.")
    paths=list(sorted(META))
    for d in store._names(COMMITS,MAX_FILES):
        if not COMMIT_NAME.fullmatch(d):raise Integrity("Invalid committed directory.")
        paths.extend(COMMITS+"/"+d+"/"+name for name in store._names(COMMITS+"/"+d,25))
        if len(paths)>MAX_FILES:raise Invalid("Backup file bound exceeded.","INPUT_LIMIT")
    data={};total=0
    for path in paths:
        raw=bounded_read(store,path);data[path]=raw;total+=len(raw)
        if total>MAX_TOTAL:raise Invalid("Backup size bound exceeded.","INPUT_LIMIT")
    fresh=store._scan()
    if fresh.sequence!=scan.sequence or fresh.last_commit!=scan.last_commit:raise Conflict("Committed state changed during backup capture.")
    # Recheck exact bytes, not merely transaction IDs.
    if any(bounded_read(store,k)!=v for k,v in data.items()):raise Conflict("Metadata changed during backup capture.")
    body={"schema":"aserf.local-backup-manifest/v1","backup_ref":ref,"project_id":store.project.project_id,"root_fingerprint":store.guard.fingerprint,
          "config_digest":store.project.config_digest,"policy_digest":store.project.policy_digest,"sequence":scan.sequence,"head_digest":scan.last_commit,
          "classification":"INTERNAL","files":rows_of(data),"total_bytes":total}
    body["manifest_digest"]=digest(body)
    return body,data
def backup_preview(store,ref):
    body,_=source_capture(store,ref)
    if exists(store.guard,ROOT) and exists(store.guard,ROOT+"/"+ref):raise Conflict("Backup destination already exists; overwrite prohibited.")
    return {"schema":"aserf.local-backup-preview/v1","destination":ROOT+"/"+ref,"manifest":body,"proposal_digest":digest({"destination":ROOT+"/"+ref,"manifest":body}),"authority":False}
def make_backup(store,ref,confirmed_digest,confirmed):
    if confirmed is not True:raise ApprovalRequired("Explicit backup confirmation required.")
    with store._lock():
        g=store.guard;body,data=source_capture(store,ref,owned_lock=True);dest=ROOT+"/"+ref
        if digest({"destination":dest,"manifest":body})!=confirmed_digest:raise Conflict("Backup proposal changed.")
        if not exists(g,ROOT):g.mkdir_new(ROOT);sync_dir(g.target(".aserf/runtime"))
        if exists(g,dest):raise Conflict("Backup destination exists; no overwrite.")
        g.mkdir_new(dest);g.mkdir_new(dest+"/files")
        created={dest+"/files"}
        for path,raw in sorted(data.items()):
            rel=dest+"/files/"+path
            for parent in reversed(PurePosixPath(rel).parents):
                d=parent.as_posix()
                if d.startswith(dest+"/files/") and d not in created:g.mkdir_new(d);created.add(d)
            g.write_new(rel,raw)
        for d in sorted(created,key=lambda x:-x.count("/")):sync_dir(g.target(d))
        store._hit("backup_before_manifest")
        if source_capture(store,ref,owned_lock=True)[0]!=body:raise Conflict("Source metadata changed; incomplete backup retained.")
        g.write_new(dest+"/manifest.json",canonical_bytes(body));sync_dir(g.target(dest));sync_dir(g.target(ROOT))
        verified,_=read_backup(store,ref)
        if verified!=body:raise Integrity("Stored backup differs from proposal.")
        return {"backup_ref":ref,"manifest_digest":body["manifest_digest"],"files":len(data),"total_bytes":body["total_bytes"],"destination":dest,"verified":True,"restored":False}

class BackupReplay(GovernanceStore):
    """Read only an already-verified in-memory backup map using original project identity."""
    def __init__(self,store,data):super().__init__(store.project,store.registry,store.clock);self.data=data
    def _names(self,rel,max_items):
        out=sorted({k[len(rel)+1:].split("/",1)[0] for k in self.data if k.startswith(rel+"/")})
        if len(out)>max_items:raise Invalid("Backup replay bound exceeded.","INPUT_LIMIT")
        return out
    def _read(self,rel):
        raw=self.data.get(rel)
        if raw is None:raise Integrity("Backup replay record missing.")
        obj=loads(raw)
        if not isinstance(obj,dict) or canonical_bytes(obj)!=raw:raise Integrity("Backup replay record not canonical.")
        return raw,obj
    def commit(self,*args,**kwargs):raise Denied("Backup replay is read-only.")
    def preview(self,*args,**kwargs):raise Denied("Backup replay is read-only.")
    def _commit_locked(self,*args,**kwargs):raise Denied("Backup replay is read-only.")
    def _lock(self,*args,**kwargs):raise Denied("Backup replay is read-only.")
    def execute_prepared(self,*args,**kwargs):raise Denied("Backup replay is read-only.")

def read_copy(store,ref,dest,*,receipt=False):
    """Internal bounded copy validator; callers use only fixed private roots."""
    valid_ref(ref);g=store.guard;no_link(g.target(dest),directory=True)
    allowed={"manifest.json","files","receipt.json"} if receipt else {"manifest.json","files"}
    if set(store._names(dest,4))!=allowed:raise Integrity("Backup or restore copy incomplete or unexpected entries.")
    m=read_canonical(g,dest+"/manifest.json",max_bytes=4*1024*1024)
    keys={"schema","backup_ref","project_id","root_fingerprint","config_digest","policy_digest","sequence","head_digest","classification","files","total_bytes","manifest_digest"}
    if set(m)!=keys or m["schema"]!="aserf.local-backup-manifest/v1" or m["backup_ref"]!=ref or m["project_id"]!=store.project.project_id or m["root_fingerprint"]!=g.fingerprint or m["config_digest"]!=store.project.config_digest or m["policy_digest"]!=store.project.policy_digest or m["classification"]!="INTERNAL":
        raise Denied("Backup identity, version, policy or root mismatch.","POLICY_PROJECT_MISMATCH")
    if m["manifest_digest"]!=digest({k:v for k,v in m.items() if k!="manifest_digest"}) or not isinstance(m["files"],list) or len(m["files"])>MAX_FILES or type(m["total_bytes"]) is not int or not 0<=m["total_bytes"]<=MAX_TOTAL:raise Integrity("Backup manifest integrity/bounds invalid.")
    data={};total=0
    for row in m["files"]:
        if not isinstance(row,dict) or set(row)!={"path","digest","size_bytes"} or not valid_file(row["path"]) or row["path"] in data or type(row["size_bytes"]) is not int or not 0<=row["size_bytes"]<=4*1024*1024:raise Integrity("Backup manifest path/size invalid.")
        raw=g.read(dest+"/files/"+row["path"],max_bytes=4*1024*1024)
        try: decoded=raw.decode("utf-8","strict")
        except UnicodeError:raise Denied("Non-text metadata copy denied.") from None
        if sensitive_text(decoded):raise Denied("Possible sensitive metadata; copy validation denied.","DATA_CLASSIFICATION_DENIED")
        if digest_bytes(raw)!=row["digest"] or len(raw)!=row["size_bytes"]:raise Integrity("Backup file mismatch.")
        total+=len(raw)
        if total>MAX_TOTAL:raise Invalid("Backup size bound exceeded.","INPUT_LIMIT")
        data[row["path"]]=raw
    if not META<=data.keys() or total!=m["total_bytes"] or m["files"]!=rows_of(data):raise Integrity("Backup metadata set invalid.")
    # No extra files/directories in copied tree. Limit actual enumeration.
    expected={}
    for path in data:
        parts=path.split("/")
        for n,part in enumerate(parts):expected.setdefault("/".join(parts[:n]),set()).add(part)
    for parent,names in expected.items():
        d=dest+"/files"+("/"+parent if parent else "")
        if set(store._names(d,MAX_FILES+1))!=names:raise Integrity("Backup tree contains unexpected entries.")
    if any(data[k]!=store.guard.read(k,max_bytes=4*1024*1024) for k in META):raise Denied("Backup bootstrap metadata differs from current registered identity.")
    scan=BackupReplay(store,data)._scan()
    if scan.sequence!=m["sequence"] or scan.last_commit!=m["head_digest"] or pending(scan.projection):raise Integrity("Backup semantic replay mismatch or pending invocation.")
    return m,scan,data

def read_backup(store,ref):
    valid_ref(ref);m,scan,_=read_copy(store,ref,ROOT+"/"+ref);return m,scan

def restore_preview(store,ref):
    m,scan=read_backup(store,ref)
    try:active=store._scan();status="same-head" if active.last_commit==scan.last_commit and active.sequence==scan.sequence else "different-head"
    except AserfError:active=None;status="active-journal-unverifiable"
    return {"schema":"aserf.local-restore-preview/v1","backup_ref":ref,"manifest_digest":m["manifest_digest"],"backup_sequence":scan.sequence,
            "backup_head_digest":scan.last_commit,"active_sequence":active.sequence if active else None,"active_status":status,
            "semantic_replay_verified":True,"target_ref":COMMITS,"apply_available":False,"authority":False,
            "reason":"Live restore/rollback is not authorized by this release; no replacement or merge."}
