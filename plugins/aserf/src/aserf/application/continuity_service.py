"""Read-only checkpoint validation, handoff artifact view, and fresh-context guidance."""
from ..domain.errors import Invalid,Denied,Integrity
from ..domain.jsoncodec import digest,canonical_bytes,digest_bytes
from ..domain.governance import instant
from ..domain.continuity import stored_manifest,resume_report
from ..infrastructure.governance_store import GovernanceStore
from ..infrastructure.continuity_observation import observe_continuity

READ_CONTINUITY=frozenset(("checkpoint.validate",))
def checkpoint_view(store,tid,ref):
    scan=store._scan();p=scan.projection;t=p.task(tid);cp=p.ref(ref,tid,"checkpoint")
    man=stored_manifest(cp,[r.data for _,r,_ in scan.requests.values()])
    obs=observe_continuity(store,p,t);report=resume_report(p,t,cp,man,obs,store.project.policy,store.registry,store.clock.now(),store.guard.fingerprint)
    staged,locked=store._pending()
    if staged or locked:report["reason_codes"]=sorted(set(report["reason_codes"]+["UNRESOLVED_LOCAL_STATE"]));report["resume_eligible"]=False
    return {"checkpoint":cp,"manifest":man,"validation":report}
def read_catalog(tool,args,project,registry,tid):
    if tool!="checkpoint.validate":raise Invalid("Unknown continuity query.")
    view=checkpoint_view(GovernanceStore(project,registry),tid,args["checkpoint_ref"]);r=view["validation"]
    return {"report_ref":digest(r),"resume_eligible":r["resume_eligible"],"reason_codes":r["reason_codes"]},["Read-only eligibility only; explicit resume confirmation and rechecks required. No restored transcript or authority."]
def inspect_local(project,registry,kind,tid,args):
    if not isinstance(args,dict) or set(args)!={"ref"} or not isinstance(args["ref"],str):raise Invalid("Explicit local record ref required.")
    store=GovernanceStore(project,registry)
    if kind=="checkpoint":return checkpoint_view(store,tid,args["ref"])
    if kind=="handoff":
        scan=store._scan();p=scan.projection;p.task(tid);h=p.ref(args["ref"],tid,"handoff")
        artifact=p.records.get(h["artifact_ref"])
        if not artifact or artifact.get("task_ref")!=tid or artifact["schema"]!="aserf.artifact/v1" or artifact["classification"]!="INTERNAL":raise Integrity("Handoff artifact binding invalid.")
        if artifact["retention_until"] and instant(store.clock.now())>=instant(artifact["retention_until"]):raise Denied("Handoff retention expired.")
        raw=project.guard.read(artifact["relative_ref"],max_bytes=65536)
        if raw!=canonical_bytes(h) or digest_bytes(raw)!=artifact["digest"] or len(raw)!=artifact["size_bytes"]:raise Integrity("Handoff artifact integrity invalid.")
        cp=p.ref(h["checkpoint_ref"],tid,"checkpoint");man=stored_manifest(cp,[r.data for _,r,_ in scan.requests.values()])
        return {"handoff":h,"checkpoint":cp,"manifest":man,"artifact":artifact,"authority":False}
    raise Invalid("Unknown continuity inspection.")
