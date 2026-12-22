"""Conservative local recovery: explicit quarantine with byte preservation; never delete state."""
from __future__ import annotations
import os,re,signal
from contextlib import contextmanager
from uuid import uuid4
from pathlib import Path
from ..domain.errors import AserfError,Invalid,Denied,Conflict,Integrity,Unavailable,ApprovalRequired
from ..domain.jsoncodec import loads,canonical_bytes,digest,digest_bytes
from .filesystem import no_link,sync_dir

RUNTIME=".aserf/runtime"
LOCK=RUNTIME+"/write.lock"
GUARD=RUNTIME+"/recover.lock"
STAGING=RUNTIME+"/staging"
RECOVERY=RUNTIME+"/recovery"
STAGE=re.compile(r"^[a-f0-9]{32}$")
REC=re.compile(r"^recovery-[a-f0-9]{32}$")
FILE=re.compile(r"^(?:draft|event|idempotency|manifest|operation|record-0[0-9])\.json$")
MAX_BYTES=8*1024*1024

def host_identity():
    if os.name!="posix":return None
    try:
        boot=Path("/proc/sys/kernel/random/boot_id").read_text().strip();ns=os.readlink("/proc/self/ns/pid")
        if not re.fullmatch(r"[0-9a-f-]{36}",boot) or not re.fullmatch(r"pid:\[\d+\]",ns):return None
        return {"boot_id":boot,"pid_namespace":ns}
    except (OSError,UnicodeError):return None

def lock_body(project_id,now,token):
    return {"schema":"aserf.foundation-lock/v2","project_id":project_id,"token":token,"pid":os.getpid(),"created_at":now,"host":host_identity()}

def exists(g,rel):
    return os.path.lexists(g.target(rel,must_exist=False))

def read_canonical(g,rel,max_bytes=65536):
    raw=g.read(rel,max_bytes=max_bytes);obj=loads(raw,max_bytes=max_bytes)
    if not isinstance(obj,dict) or canonical_bytes(obj)!=raw:raise Integrity("Recovery metadata is not canonical.")
    return obj

def lock_status(store):
    g=store.guard
    if not exists(g,LOCK):return {"status":"absent","digest":None}
    try:
        raw=g.read(LOCK,max_bytes=4096);v=loads(raw)
        d=digest_bytes(raw)
        if canonical_bytes(v)!=raw or not isinstance(v,dict) or v.get("project_id")!=store.project.project_id:return {"status":"unknown","digest":d}
        if set(v)!={"schema","project_id","token","pid","created_at","host"} or v["schema"]!="aserf.foundation-lock/v2" or type(v["pid"]) is not int or v["pid"]<=0 or not isinstance(v["token"],str) or not STAGE.fullmatch(v["token"]) or host_identity() is None or v["host"]!=host_identity():return {"status":"legacy-or-unverified","digest":d}
        store.registry.validate_common("timestamp",v["created_at"])
        try:os.kill(v["pid"],0)
        except ProcessLookupError:return {"status":"dead-local-owner","digest":d}
        except (PermissionError,OSError):return {"status":"unknown","digest":d}
        return {"status":"live-or-reused-pid","digest":d}
    except AserfError:return {"status":"unknown","digest":None}

def stage_manifest(store,rel):
    g=store.guard;no_link(g.target(rel),directory=True);names=store._names(rel,25);total=0;rows=[]
    for name in names:
        if not FILE.fullmatch(name):raise Integrity("Unexpected uncommitted filename; quarantine denied.")
        raw=g.read(rel+"/"+name,max_bytes=4*1024*1024);total+=len(raw)
        if total>MAX_BYTES:raise Invalid("Uncommitted stage exceeds quarantine bound.","INPUT_LIMIT")
        rows.append({"name":name,"digest":digest_bytes(raw),"size_bytes":len(raw)})
    return rows

def archive_manifest(store,kind,rel):
    if kind=="stage":return stage_manifest(store,rel)
    raw=store.guard.read(rel,max_bytes=4096);return [{"name":"write.lock","digest":digest_bytes(raw),"size_bytes":len(raw)}]

def read_recovery(store,ref):
    if not isinstance(ref,str) or not REC.fullmatch(ref):raise Invalid("Invalid recovery ref.")
    g=store.guard;root=RECOVERY+"/"+ref;no_link(g.target(root),directory=True)
    intent=read_canonical(g,root+"/intent.json")
    keys={"schema","project_id","root_fingerprint","ref","kind","source_ref","manifest","head_digest","sequence","proposal_digest","local_confirmation"}
    if set(intent)!=keys or intent["schema"]!="aserf.local-recovery-intent/v1" or intent["project_id"]!=store.project.project_id or intent["root_fingerprint"]!=g.fingerprint or intent["ref"]!=ref or intent["kind"] not in ("stage","lock") or intent["local_confirmation"] is not True:
        raise Integrity("Recovery intent binding invalid.")
    expected=STAGING+"/"+ref0(intent) if intent["kind"]=="stage" else LOCK
    if intent["source_ref"]!=expected:raise Integrity("Recovery source binding invalid.")
    if intent["proposal_digest"]!=digest({k:v for k,v in intent.items() if k not in ("proposal_digest","local_confirmation")}):raise Integrity("Recovery confirmation digest invalid.")
    archive=root+"/quarantine"
    receipt_path=root+"/receipt.json"
    receipt=read_canonical(g,receipt_path) if exists(g,receipt_path) else None
    if receipt:
        if set(receipt)!={"schema","project_id","ref","proposal_digest","manifest_digest","status","created_at","digest"} or receipt["schema"]!="aserf.local-recovery-receipt/v1" or receipt["project_id"]!=store.project.project_id or receipt["ref"]!=ref or receipt["proposal_digest"]!=intent["proposal_digest"] or receipt["manifest_digest"]!=digest(intent["manifest"]) or receipt["status"]!="quarantined" or receipt["digest"]!=digest({k:v for k,v in receipt.items() if k!="digest"}):
            raise Integrity("Recovery receipt binding invalid.")
        if not exists(g,archive):raise Integrity("Quarantine is missing.")
        if archive_manifest(store,intent["kind"],archive)!=intent["manifest"]:raise Integrity("Quarantine bytes changed.")
    return intent,receipt

def ref0(intent):
    s=intent.get("source_ref","")
    name=s.rsplit("/",1)[-1]
    if not STAGE.fullmatch(name):raise Integrity("Invalid stage reference in recovery intent.")
    return name

def unresolved_recoveries(store):
    g=store.guard
    if not exists(g,RECOVERY):return []
    refs=store._names(RECOVERY,100);out=[]
    for ref in refs:
        try:
            _,r=read_recovery(store,ref)
            if r is None:out.append(ref)
        except AserfError:out.append(ref if REC.fullmatch(ref) else "unknown")
    return out

def recovery_guard_present(store):
    return exists(store.guard,GUARD)

@contextmanager
def recovery_guard(store):
    g=store.guard;body=lock_body(store.project.project_id,store.clock.now(),uuid4().hex)
    store.project.revalidate(store.registry)
    try:g.write_new(GUARD,canonical_bytes(body))
    except Conflict as e:raise Conflict("Recovery guard exists; no automatic lock removal.","LOCK_CONFLICT") from e
    try:
        sync_dir(g.target(RUNTIME));yield
    finally:
        if read_canonical(g,GUARD,4096)!=body:raise Integrity("Recovery guard ownership changed.")
        g.target(GUARD).unlink();sync_dir(g.target(RUNTIME))

def inspect_recovery(store):
    scan=store._scan();lock=lock_status(store);stages=[]
    for token in store._names(STAGING,100):
        if not STAGE.fullmatch(token):stages.append({"stage_ref":"unknown","status":"unsafe"});continue
        try:rows=stage_manifest(store,STAGING+"/"+token);stages.append({"stage_ref":token,"status":"uncommitted","manifest":rows,"manifest_digest":digest(rows)})
        except AserfError:stages.append({"stage_ref":token,"status":"unsafe"})
    completed=[];unresolved=[]
    if exists(store.guard,RECOVERY):
        for ref in store._names(RECOVERY,100):
            try:
                i,r=read_recovery(store,ref)
                (completed if r else unresolved).append({"ref":ref,"receipt":r,"kind":i["kind"]})
            except AserfError:unresolved.append({"ref":ref if REC.fullmatch(ref) else "unknown","status":"unverifiable"})
    return {"project_id":store.project.project_id,"sequence":scan.sequence,"head_digest":scan.last_commit,"writer_lock":lock,"recovery_guard":recovery_guard_present(store),"stages":stages,"completed":completed,"unresolved":unresolved,"authority":False}

def proposal(store,kind,ref):
    g=store.guard;scan=store._scan()
    if kind=="reconcile":
        intent,receipt=read_recovery(store,ref)
        if receipt:raise Conflict("Recovery already reconciled.")
        if scan.sequence!=intent["sequence"] or scan.last_commit!=intent["head_digest"]:raise Conflict("Journal changed since quarantine intent.")
        root=RECOVERY+"/"+ref;archive=root+"/quarantine";source=intent["source_ref"]
        a=exists(g,archive);b=exists(g,source)
        if a==b:raise Conflict("Quarantine source/archive presence uncertain.")
        if archive_manifest(store,intent["kind"],archive if a else source)!=intent["manifest"]:raise Integrity("Quarantine bytes differ.")
        if intent["kind"]=="lock" and b and lock_status(store)!={"status":"dead-local-owner","digest":intent["manifest"][0]["digest"]}:raise Denied("Cannot establish dead lock owner.")
        if (intent["kind"]=="stage" or a) and lock_status(store)["status"]!="absent":raise Conflict("Active/unverified writer lock blocks reconciliation.")
        body={"schema":"aserf.local-recovery-reconcile/v1","project_id":store.project.project_id,"ref":ref,"intent_digest":intent["proposal_digest"],"archive_present":a,"head_digest":scan.last_commit}
        return {"kind":"reconcile","ref":ref,"body":body,"proposal_digest":digest(body)}
    if unresolved_recoveries(store):raise Conflict("Unresolved recovery intent; reconcile before a new quarantine.")
    if kind=="stage":
        if not isinstance(ref,str) or not STAGE.fullmatch(ref):raise Invalid("Exact uncommitted stage ref required.")
        if lock_status(store)["status"]!="absent":raise Conflict("Writer lock blocks stage quarantine.")
        source=STAGING+"/"+ref;rows=stage_manifest(store,source)
    elif kind=="lock":
        if ref!="write.lock":raise Invalid("Only exact writer lock may be quarantined.")
        status=lock_status(store)
        if status["status"]!="dead-local-owner":raise Denied("Legacy, live or unverifiable writer lock cannot be moved.")
        source=LOCK;rows=archive_manifest(store,"lock",source)
        if rows[0]["digest"]!=status["digest"]:raise Conflict("Writer lock changed.")
    else:raise Invalid("Unknown recovery mode.")
    seed={"project_id":store.project.project_id,"source_ref":source,"manifest":rows,"head_digest":scan.last_commit,"sequence":scan.sequence}
    recovery_ref="recovery-"+digest(seed)[7:39]
    body={"schema":"aserf.local-recovery-intent/v1","project_id":store.project.project_id,"root_fingerprint":g.fingerprint,"ref":recovery_ref,"kind":kind,"source_ref":source,"manifest":rows,"head_digest":scan.last_commit,"sequence":scan.sequence}
    return {"kind":kind,"ref":recovery_ref,"body":body,"proposal_digest":digest(body)}

def apply_recovery(store,kind,ref,confirmed_digest,confirmed):
    if confirmed is not True:raise ApprovalRequired("Explicit local recovery confirmation required.")
    with recovery_guard(store):
        g=store.guard;candidate=proposal(store,kind,ref)
        if candidate["proposal_digest"]!=confirmed_digest:raise Conflict("Recovery proposal changed.")
        root=RECOVERY+"/"+candidate["ref"]
        if kind=="reconcile":intent,_=read_recovery(store,candidate["ref"])
        else:
            if not exists(g,RECOVERY):g.mkdir_new(RECOVERY);sync_dir(g.target(RUNTIME))
            g.mkdir_new(root);intent={**candidate["body"],"proposal_digest":confirmed_digest,"local_confirmation":True}
            g.write_new(root+"/intent.json",canonical_bytes(intent));sync_dir(g.target(root));sync_dir(g.target(RECOVERY))
            store._hit("recovery_after_intent")
        source=intent["source_ref"];archive=root+"/quarantine"
        if not exists(g,archive):
            if archive_manifest(store,intent["kind"],source)!=intent["manifest"]:raise Conflict("Quarantine source changed.")
            if intent["kind"]=="lock":
                if lock_status(store)!={"status":"dead-local-owner","digest":intent["manifest"][0]["digest"]}:raise Denied("Writer lock is not proven dead.")
            elif lock_status(store)["status"]!="absent":raise Conflict("Writer lock appeared.")
            if exists(g,archive):raise Conflict("Quarantine destination exists.")
            os.rename(g.target(source),g.target(archive,must_exist=False))
            sync_dir(g.target(STAGING if intent["kind"]=="stage" else RUNTIME));sync_dir(g.target(root))
            store._hit("recovery_after_move")
        if archive_manifest(store,intent["kind"],archive)!=intent["manifest"]:raise Integrity("Quarantined bytes differ.")
        receipt={"schema":"aserf.local-recovery-receipt/v1","project_id":store.project.project_id,"ref":candidate["ref"],"proposal_digest":intent["proposal_digest"],"manifest_digest":digest(intent["manifest"]),"status":"quarantined","created_at":store.clock.now()}
        receipt["digest"]=digest(receipt)
        g.write_new(root+"/receipt.json",canonical_bytes(receipt));sync_dir(g.target(root));sync_dir(g.target(RECOVERY))
        return receipt
