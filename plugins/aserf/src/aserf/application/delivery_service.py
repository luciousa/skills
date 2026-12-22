"""Read-only delivery and evidence views. Raw catalog mutation remains unavailable."""
from ..domain.errors import Invalid,Denied
from ..domain.jsoncodec import digest
from ..domain.delivery import (REQUIREMENT,CRITERIA,review_info,trace_matrix,delivery_assessment,
    evidence_status,task_bound)
from ..domain.context import bounded_ids
from ..domain.continuity import validate_observation
from ..infrastructure.governance_store import GovernanceStore
from ..infrastructure.continuity_observation import observe_continuity

READ_DELIVERY=frozenset(("evidence.validate",))
def state(store,tid):
    scan=store._scan();p=scan.projection;t=p.task(tid)
    prior=[{"data":r.data,"revision":r.task_revision} for _,r,_ in scan.requests.values()]
    obs=observe_continuity(store,p,t);now=store.clock.now()
    validate_observation(obs,p,t,store.project.policy,store.registry,now,store.guard.fingerprint)
    return p,t,prior,obs,now

def read_catalog(tool,args,project,registry,tid):
    if tool!="evidence.validate":raise Invalid("Unknown delivery read operation.")
    bounded_ids(args["evidence_refs"]);store=GovernanceStore(project,registry);p,t,prior,obs,now=state(store,tid)
    task_bound(p,t,project.policy);p.ref(args["snapshot_ref"],tid,"snapshot")
    groups={"valid":[],"stale":[],"unknown":[]};staged,locked=store._pending()
    for ref in args["evidence_refs"]:
        ev=p.ref(ref,tid,"evidence")
        value="unknown" if staged or locked else evidence_status(p,t,ev,obs,project.policy,project.policy_digest,now,prior,args["snapshot_ref"])
        if value=="valid" and ev["kind"]=="command-receipt":
            from ..domain.synthetic_application import COMMAND as APP_COMMAND
            run=p.ref(ev["source_ref"],tid,"verification-run")
            if run["command_id"]==APP_COMMAND:
                from .verification_service import application_run_status
                verdict=application_run_status(store,p,t,run)["status"]
                value={"current":"valid","stale":"stale","unknown":"unknown"}[verdict]
        groups[value].append(ref)
    report={"snapshot_ref":args["snapshot_ref"],"task_id":tid,"revision":t["revision"],"repository_digest":digest(obs["repository"]) if obs["repository"] else None,**groups}
    return {"report_ref":digest(report),"valid_refs":groups["valid"],"stale_refs":groups["stale"],"unknown_refs":groups["unknown"]},["Current provenance only; valid evidence is not proof of a passing criterion. Synthetic receipts never satisfy app acceptance."]

def inspect_local(project,registry,kind,tid,args):
    if not isinstance(args,dict):raise Invalid("Delivery inspection requires object.")
    if kind=="delivery-contract":
        if args or tid is not None:raise Invalid("Contract inspection needs no task or args.")
        return {"mode":"PLAN_ONLY","requirement_kind":"constraint","requirement_statement":REQUIREMENT,"criteria":[{"evidence_kind":k,"statement":v,"required":True} for k,v in CRITERIA.items()],
            "authority":False,"warning":"Exact closed metadata deliverable only; no application acceptance."}
    store=GovernanceStore(project,registry)
    if kind=="completion":
        if set(args)!={"ref"}:raise Invalid("Explicit completion record ref required.")
        bounded_ids([args["ref"]]);scan=store._scan();p=scan.projection;p.task(tid);c=p.ref(args["ref"],tid,"completion")
        data=next((r.data for _,r,_ in scan.requests.values() if r.data.get("completion_ref")==c["record_id"]),None)
        if data is None:raise Denied("Completion receipt provenance not found.")
        return {"completion":c,"final_snapshot":p.ref(c["final_snapshot_ref"],tid,"snapshot"),"historical_result":data,"authority":False,"historical_only":True}
    if kind in ("review","delivery-trace","completion-gates"):
        need={"review_ref","final"} if kind=="completion-gates" else {"review_ref"}
        if set(args)!=need or ("final" in args and type(args["final"]) is not bool):raise Invalid("Explicit review ref and, for gate inspection, final Boolean required.")
        bounded_ids([args["review_ref"]]);p,t,prior,obs,now=state(store,tid);task_bound(p,t,project.policy);review=p.ref(args["review_ref"],tid,"review")
        if kind=="review":
            info=review_info(p,t,review,obs,project.policy,project.policy_digest,now,prior)
            return {"review":review,"validation":info,"findings":[p.ref(x,tid,"finding") for x in review["finding_refs"]],"all_task_findings":p.family(tid,"finding"),"authority":False}
        if kind=="delivery-trace":
            info,rows=trace_matrix(p,t,review,obs,project.policy,project.policy_digest,now,prior)
            staged,locked=store._pending()
            if staged or locked:
                for row in rows:row["trace_current"]=False;row["effective_outcome"]="unknown"
            return {"review":info,"criteria":rows,"authority":False,"application_verified":False}
        report=delivery_assessment(p,t,review,obs,project.policy,project.policy_digest,now,prior,registry,final=args["final"])
        staged,locked=store._pending()
        if staged or locked:
            report["eligible"]=False;report["gate_results"].append({"gate_id":"local-state","status":"fail","reason":"UNRESOLVED_LOCAL_STATE"})
        return report
    raise Invalid("Unknown delivery inspection.")
