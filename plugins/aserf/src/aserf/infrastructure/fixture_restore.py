"""Physical same-identity restore rehearsal to a new private, inert directory.

Never activates a journal or changes a live project. No cross-root remapping,
overwrite, cleanup, source-code copy, shell execution or schema transformation.
"""
from __future__ import annotations
import re
from pathlib import PurePosixPath
from ..domain.errors import AserfError,Invalid,Denied,Conflict,Integrity,ApprovalRequired,Unavailable
from ..domain.jsoncodec import digest,canonical_bytes
from ..domain.verification import pending,COMMAND
from .backup import ROOT as BACKUPS,valid_ref,read_copy
from .filesystem import sync_dir
from .recovery import exists,read_canonical

ROOT=".aserf/runtime/restores"
REF=re.compile(r"^restore-[a-z0-9][a-z0-9-]{0,47}$")
VERSION="1.0.0"

def target_ref(ref):
    if not isinstance(ref,str) or not REF.fullmatch(ref):raise Invalid("Restore target must be restore- followed by a short lowercase slug.")
    return ROOT+"/"+ref

def local_fixture(store):
    store.project.revalidate(store.registry)
    if store.project.config["profiles"]!=["generic"] or store.project.policy["allowed_command_ids"]!=[COMMAND]:
        raise Denied("Physical rehearsal requires explicit generic synthetic project initialization.")

def active_status(store):
    try:
        scan=store._scan()
        return {"status":"verified","sequence":scan.sequence,"head_digest":scan.last_commit,"pending":bool(pending(scan.projection))}
    except AserfError:return {"status":"unverifiable","sequence":None,"head_digest":None,"pending":None}

def restore_proposal(store,backup_ref,restore_ref,*,owned_lock=False):
    local_fixture(store);dest=target_ref(restore_ref);valid_ref(backup_ref);g=store.guard
    staged,locked=store._pending()
    if staged or (locked and not owned_lock):raise Conflict("Unresolved staging/recovery or writer guard blocks fixture restore.")
    if exists(g,ROOT) and exists(g,dest):raise Conflict("Restore target exists; no overwrite or cleanup.")
    m,scan,data=read_copy(store,backup_ref,BACKUPS+"/"+backup_ref)
    active=active_status(store)
    if active["pending"] is True:raise Conflict("Pending active invocation blocks fixture restore.")
    body={"schema":"aserf.local-fixture-restore-proposal/v1","backup_ref":backup_ref,"restore_ref":restore_ref,"destination":dest,
        "project_id":store.project.project_id,"root_fingerprint":g.fingerprint,"policy_digest":store.project.policy_digest,
        "config_digest":store.project.config_digest,"backup_manifest_digest":m["manifest_digest"],"backup_sequence":scan.sequence,
        "backup_head_digest":scan.last_commit,"file_count":len(data),"total_bytes":m["total_bytes"],"active":active,"live_activation":False}
    return {"proposal":body,"proposal_digest":digest(body),"authority":False},m,data

def preview_restore(store,backup_ref,restore_ref):
    return restore_proposal(store,backup_ref,restore_ref)[0]

def inspect_restore(store,restore_ref):
    local_fixture(store);dest=target_ref(restore_ref);g=store.guard
    receipt=read_canonical(g,dest+"/receipt.json")
    keys={"schema","project_id","root_fingerprint","restore_ref","backup_ref","manifest_digest","proposal_digest","sequence","head_digest","file_count","total_bytes","status","live_activation","created_at","digest","proposal"}
    if set(receipt)!=keys or receipt["schema"]!="aserf.local-fixture-restore-receipt/v1" or receipt["project_id"]!=store.project.project_id or receipt["root_fingerprint"]!=g.fingerprint or receipt["restore_ref"]!=restore_ref or receipt["status"]!="verified-inert" or receipt["live_activation"] is not False or receipt["digest"]!=digest({k:v for k,v in receipt.items() if k!="digest"}):
        raise Integrity("Restore receipt integrity or identity invalid.")
    valid_ref(receipt["backup_ref"])
    m,scan,data=read_copy(store,receipt["backup_ref"],dest,receipt=True)
    body=receipt["proposal"]
    if not isinstance(body,dict) or set(body)!={"schema","backup_ref","restore_ref","destination","project_id","root_fingerprint","policy_digest","config_digest","backup_manifest_digest","backup_sequence","backup_head_digest","file_count","total_bytes","active","live_activation"} or receipt["proposal_digest"]!=digest(body):
        raise Integrity("Restore confirmation proposal invalid.")
    if (body["schema"]!="aserf.local-fixture-restore-proposal/v1" or body["backup_ref"]!=receipt["backup_ref"] or body["restore_ref"]!=restore_ref or body["destination"]!=dest or body["project_id"]!=store.project.project_id or body["root_fingerprint"]!=g.fingerprint or body["policy_digest"]!=store.project.policy_digest or body["config_digest"]!=store.project.config_digest or body["backup_manifest_digest"]!=m["manifest_digest"] or body["backup_sequence"]!=scan.sequence or body["backup_head_digest"]!=scan.last_commit or body["file_count"]!=len(data) or body["total_bytes"]!=m["total_bytes"] or body["live_activation"] is not False):
        raise Integrity("Restore copy differs from confirmed proposal.")
    if receipt["manifest_digest"]!=m["manifest_digest"] or receipt["sequence"]!=scan.sequence or receipt["head_digest"]!=scan.last_commit or receipt["file_count"]!=len(data) or receipt["total_bytes"]!=m["total_bytes"]:
        raise Integrity("Restored copy differs from receipt.")
    store.registry.validate_common("timestamp",receipt["created_at"])
    return {"receipt":receipt,"semantic_replay_verified":True,"active_now":active_status(store),"live_activation":False,"authority":False,
            "task_count":len(scan.projection.tasks),"restored_records":scan.records}

def make_restore(store,backup_ref,restore_ref,confirmed_digest,confirmed):
    if confirmed is not True:raise ApprovalRequired("Explicit fixture restore confirmation required.")
    with store._lock():
        g=store.guard;preview,m,data=restore_proposal(store,backup_ref,restore_ref,owned_lock=True);body=preview["proposal"];dest=body["destination"]
        if preview["proposal_digest"]!=confirmed_digest:raise Conflict("Restore proposal changed.")
        if not exists(g,ROOT):g.mkdir_new(ROOT);sync_dir(g.target(".aserf/runtime"))
        g.mkdir_new(dest);g.mkdir_new(dest+"/files");created={dest+"/files"}
        for p,raw in sorted(data.items()):
            path=dest+"/files/"+p
            for parent in reversed(PurePosixPath(path).parents):
                d=parent.as_posix()
                if d.startswith(dest+"/files/") and d not in created:g.mkdir_new(d);created.add(d)
            g.write_new(path,raw)
        for d in sorted(created,key=lambda d:-d.count("/")):sync_dir(g.target(d))
        g.write_new(dest+"/manifest.json",canonical_bytes(m));sync_dir(g.target(dest));sync_dir(g.target(ROOT))
        store._hit("fixture_restore_before_receipt")
        copied,scan,restored=read_copy(store,backup_ref,dest)
        fresh,_,_=read_copy(store,backup_ref,BACKUPS+"/"+backup_ref)
        if copied!=m or fresh!=m or restored!=data or active_status(store)!=body["active"]:
            raise Conflict("Restore source, copied bytes or live head changed; partial inert target preserved.")
        receipt={"schema":"aserf.local-fixture-restore-receipt/v1","project_id":store.project.project_id,"root_fingerprint":g.fingerprint,
            "restore_ref":restore_ref,"backup_ref":backup_ref,"manifest_digest":m["manifest_digest"],"proposal_digest":confirmed_digest,
            "sequence":scan.sequence,"head_digest":scan.last_commit,"file_count":len(data),"total_bytes":m["total_bytes"],"status":"verified-inert",
            "live_activation":False,"created_at":store.clock.now(),"proposal":body}
        receipt["digest"]=digest(receipt);g.write_new(dest+"/receipt.json",canonical_bytes(receipt));sync_dir(g.target(dest));sync_dir(g.target(ROOT))
        return inspect_restore(store,restore_ref)

def migration_check(store,backup_ref,target_version):
    if target_version!=VERSION:raise Unavailable("Only unchanged normative schema version 1.0.0 is supported; no transformation or future-major migration.")
    valid_ref(backup_ref);m,scan,_=read_copy(store,backup_ref,BACKUPS+"/"+backup_ref)
    body={"schema":"aserf.local-migration-check/v1","source_version":VERSION,"target_version":VERSION,"backup_ref":backup_ref,"manifest_digest":m["manifest_digest"],
        "project_id":store.project.project_id,"sequence":scan.sequence,"head_digest":scan.last_commit,"compatible":True,"semantic_replay_verified":True,
        "transformed":False,"live_activation":False,"authority":False}
    return {**body,"report_digest":digest(body)}
