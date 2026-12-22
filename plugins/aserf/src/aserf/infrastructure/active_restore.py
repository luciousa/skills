"""Same-head synthetic journal repair, retaining the entire displaced generation.

No history rollback, application restoration, cross-root restore or schema change.
"""
import re
from pathlib import PurePosixPath
from ..domain.errors import Invalid,Denied,Integrity,Conflict,ApprovalRequired
from ..domain.jsoncodec import digest,canonical_bytes
from ..domain.synthetic_application import COMMAND
from .backup import ROOT as BACKUPS,read_copy,valid_ref,rows_of,MAX_FILES,MAX_TOTAL
from .state import COMMITS,RUNTIME
from .filesystem import no_link,sync_dir
from .recovery import exists,read_canonical
from .fixture_execution import exchange

ROOT=RUNTIME+"/active-restores"
REF=re.compile(r"^repair-[a-z0-9][a-z0-9-]{0,47}$")

def dest(ref):
    if not isinstance(ref,str) or not REF.fullmatch(ref):raise Invalid("Repair ref must be repair- followed by a lowercase slug.")
    return ROOT+"/"+ref

def synthetic_only(store):
    store.project.revalidate(store.registry)
    if (store.project.config["profiles"]!=["generic"] or COMMAND not in store.project.policy["allowed_command_ids"]):
        raise Denied("Same-head repair limited to initialized closed synthetic application projects.")

def copy_source(store,backup):
    valid_ref(backup)
    m,scan,data=read_copy(store,backup,BACKUPS+"/"+backup)
    payload={k[len(COMMITS)+1:]:v for k,v in data.items() if k.startswith(COMMITS+"/")}
    if not payload:raise Denied("Repair requires nonempty committed journal.")
    return m,scan,payload

def journal_inventory(store,root,expected,*,same_manifests=True,complete=False):
    """Require identical transaction dirs, no extra paths, exact original manifests."""
    g=store.guard;no_link(g.target(root),directory=True);groups={}
    for k,v in expected.items():
        tx,name=k.split("/")
        groups.setdefault(tx,{})[name]=v
    if set(store._names(root,MAX_FILES))!=set(groups):raise Conflict("Transaction set differs; rollback or history merge denied.")
    actual={};total=0
    for tx,files in sorted(groups.items()):
        folder=root+"/"+tx;no_link(g.target(folder),directory=True)
        names=set(store._names(folder,25))
        if "manifest.json" not in names or not names<=files.keys() or (complete and names!=set(files)):
            raise Conflict("Manifest missing or unexpected journal paths; repair denied.")
        for name in sorted(names):
            raw=g.read(folder+"/"+name,max_bytes=4*1024*1024);total+=len(raw)
            if total>MAX_TOTAL:raise Invalid("Repair input bound exceeded.")
            if name=="manifest.json" and same_manifests and raw!=files[name]:raise Conflict("Manifest differs; cannot establish identical history.")
            actual[tx+"/"+name]=raw
    return actual

def intent_at(store,ref):
    d=dest(ref);i=read_canonical(store.guard,d+"/intent.json",max_bytes=4*1024*1024)
    if (set(i)!={"schema","repair_ref","backup_ref","project_id","root_fingerprint","backup_manifest_digest","sequence","head_digest","before","after"} or
        i["schema"]!="aserf.same-head-repair/v1" or i["repair_ref"]!=ref or i["project_id"]!=store.project.project_id or i["root_fingerprint"]!=store.guard.fingerprint):
        raise Integrity("Repair intent invalid.")
    return i

def receipt_at(store,ref,i):
    r=read_canonical(store.guard,dest(ref)+"/receipt.json")
    if (set(r)!={"schema","proposal_digest","status","recorded_at","digest"} or r["schema"]!="aserf.same-head-repair-receipt/v1" or
        r["proposal_digest"]!=digest(i) or r["status"] not in ("repaired","reconciled-repaired","reconciled-unapplied") or
        digest({k:v for k,v in r.items() if k!="digest"})!=r["digest"]):raise Integrity("Repair receipt invalid.")
    return r

def unresolved(store):
    g=store.guard
    if not exists(g,ROOT):return 0
    count=0
    for ref in store._names(ROOT,MAX_FILES):
        d=dest(ref);no_link(g.target(d),directory=True)
        if not exists(g,d+"/receipt.json"):count+=1
        else:receipt_at(store,ref,intent_at(store,ref))
    return count

def proposal(store,backup,ref,*,owned=False):
    synthetic_only(store);g=store.guard;d=dest(ref)
    staged,locked=store._pending()
    if staged or (locked and not owned):raise Conflict("Pending or locked state prevents repair.")
    if exists(g,ROOT) and exists(g,d):raise Conflict("Repair slot exists; no overwrite.")
    m,scan,expected=copy_source(store,backup)
    old=journal_inventory(store,COMMITS,expected)
    if old==expected:raise Denied("Active journal already matches backup; no repair needed.")
    body={"schema":"aserf.same-head-repair/v1","repair_ref":ref,"backup_ref":backup,
          "project_id":store.project.project_id,"root_fingerprint":g.fingerprint,"backup_manifest_digest":m["manifest_digest"],
          "sequence":scan.sequence,"head_digest":scan.last_commit,"before":rows_of(old),"after":rows_of(expected)}
    return {"proposal":body,"proposal_digest":digest(body),"authority":False},expected

def preview(store,backup,ref):return proposal(store,backup,ref)[0]

def write_receipt(store,ref,i,status):
    g=store.guard;d=dest(ref)
    r={"schema":"aserf.same-head-repair-receipt/v1","proposal_digest":digest(i),"status":status,"recorded_at":store.clock.now()}
    r["digest"]=digest(r);g.write_new(d+"/receipt.json",canonical_bytes(r));sync_dir(g.target(d));sync_dir(g.target(ROOT))
    return {"receipt":r,"repair_ref":ref,"retained_generation":d+"/candidate","head_digest":i["head_digest"],
            "active_repaired":status!="reconciled-unapplied","authority":False}

def apply(store,backup,ref,confirmed_digest,confirmed):
    if confirmed is not True:raise ApprovalRequired("Exact repair confirmation required.")
    with store._lock():
        q,expected=proposal(store,backup,ref,owned=True);i=q["proposal"]
        if q["proposal_digest"]!=confirmed_digest:raise Conflict("Repair proposal changed.")
        g=store.guard;d=dest(ref)
        if not exists(g,ROOT):g.mkdir_new(ROOT);sync_dir(g.target(RUNTIME))
        g.mkdir_new(d);g.write_new(d+"/intent.json",canonical_bytes(i));sync_dir(g.target(d));sync_dir(g.target(ROOT))
        candidate=d+"/candidate";g.mkdir_new(candidate)
        for tx in sorted({k.split("/")[0] for k in expected}):g.mkdir_new(candidate+"/"+tx)
        for k,raw in sorted(expected.items()):g.write_new(candidate+"/"+k,raw)
        for tx in sorted({k.split("/")[0] for k in expected}):sync_dir(g.target(candidate+"/"+tx))
        sync_dir(g.target(candidate));sync_dir(g.target(d))
        store._hit("active_restore_before_exchange")
        if rows_of(journal_inventory(store,COMMITS,expected))!=i["before"] or journal_inventory(store,candidate,expected,complete=True)!=expected:
            raise Conflict("Active or candidate bytes changed before publication.")
        exchange(g.target(COMMITS),g.target(candidate));sync_dir(g.target(RUNTIME));sync_dir(g.target(d))
        store._hit("active_restore_after_exchange")
        if journal_inventory(store,COMMITS,expected,complete=True)!=expected or rows_of(journal_inventory(store,candidate,expected))!=i["before"]:
            raise Integrity("Exchange cannot be verified; retain both generations.")
        scan=store._scan()
        if scan.sequence!=i["sequence"] or scan.last_commit!=i["head_digest"]:raise Integrity("Repaired journal replay mismatch.")
        return write_receipt(store,ref,i,"repaired")

def inspect(store,ref):
    synthetic_only(store);i=intent_at(store,ref);g=store.guard;d=dest(ref)
    if exists(g,d+"/receipt.json"):
        r=receipt_at(store,ref,i)
        return {"intent":i,"receipt":r,"status":r["status"],"historical_only":True,"authority":False}
    m,scan,expected=copy_source(store,i["backup_ref"])
    if m["manifest_digest"]!=i["backup_manifest_digest"] or scan.sequence!=i["sequence"] or scan.last_commit!=i["head_digest"] or rows_of(expected)!=i["after"]:
        raise Integrity("Repair backup differs from intent.")
    actual=rows_of(journal_inventory(store,COMMITS,expected))
    if actual==i["after"] and exists(g,d+"/candidate") and rows_of(journal_inventory(store,d+"/candidate",expected))==i["before"]:
        status="reconciled-repaired"
    elif actual==i["before"]:
        status="reconciled-unapplied"
    else:raise Conflict("Uncertain generation; preserve both; no automatic promotion.")
    body={"intent_digest":digest(i),"observed_status":status,"repair_ref":ref}
    return {"intent":i,"status":"unknown-pending","reconciliation":body,"proposal_digest":digest(body),"authority":False}

def reconcile(store,ref,confirmed_digest,confirmed):
    if confirmed is not True:raise ApprovalRequired("Exact repair reconciliation confirmation required.")
    with store._lock():
        staged,_=store._pending()
        if staged!=1 or unresolved(store)!=1:raise Conflict("Repair must be the sole unresolved state operation.")
        q=inspect(store,ref)
        if q.get("proposal_digest")!=confirmed_digest or q["status"]!="unknown-pending":raise Conflict("Repair reconciliation changed.")
        status=q["reconciliation"]["observed_status"]
        if status=="reconciled-repaired":
            scan=store._scan()
            if scan.sequence!=q["intent"]["sequence"] or scan.last_commit!=q["intent"]["head_digest"]:raise Integrity("Repaired head mismatch.")
        return write_receipt(store,ref,q["intent"],status)
