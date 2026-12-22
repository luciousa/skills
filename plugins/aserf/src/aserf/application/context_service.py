"""Local read-only context and memory boundary."""
from datetime import timedelta
from ..domain.errors import Invalid,Denied
from ..domain.jsoncodec import digest
from ..domain.governance import instant
from ..domain.context import build_context,validate_args,resolve_skills,query_memory,visible_memory,ref,classification_limit,safe_source
from ..infrastructure.instructions import inspect_instructions
from ..infrastructure.governance_store import GovernanceStore
def compile_preview(store,p,t,args):
    validate_args("context.capture",args);obs=store.context_observation(p,t,args);now=store.clock.now()
    packet,payload,res=build_context(p,t,args,registry=store.registry,policy=store.project.policy,now=now,obs=obs,rid="preview-"+digest({"task":t["task_id"],"args":args,"observation":obs})[7:39])
    return {"schema":"aserf.local-context-preview/v1","packet":packet,"payload":payload,"skill_resolution":res,"instruction_report":obs["instructions"],"data_only":True,"authority":False,"persisted":False}
def read_catalog(tool,args,project,registry,tid):
    if tool=="skill.list":return {"skill_ids":registry.skills().list(args.get("group"),args.get("mode"),args.get("version"))},["Declarative registry; no authority."]
    store=GovernanceStore(project,registry);p=store.view();now=store.clock.now()
    if tool=="memory.query":return query_memory(p,now,args["limit"],args.get("topic"),args.get("kind"),tid),["Explicit task/project scope; current, unexpired reference records only."]
    t=p.task(tid)
    if tool=="skill.resolve":
        res=resolve_skills(p,t,registry,args["skill_ids"],args.get("versions"),args.get("context_refs",[]),classification_limit(p,t),now)
        return {"resolution_ref":res["resolution_ref"],"skill_ids":[s["id"] for s in res["selected"]],"missing":res["missing"]},["Transient resolution; gaps are not approval or evidence."]
    if tool=="context.build":
        r=compile_preview(store,p,t,args);packet=r["packet"]
        return {"packet_ref":digest(packet),"selected_bytes":packet["selected_bytes"],"omitted_count":sum(e["status"]!="included" for e in packet["entries"])},["Transient manifest digest; no write. Local inspect shows data-only payload."]
    raise Invalid("Unknown phase 3 query.")
def inspect_local(project,registry,kind,tid,args):
    if not isinstance(args,dict):raise Invalid("Inspection requires JSON object.")
    store=GovernanceStore(project,registry);p=store.view();now=store.clock.now()
    if kind=="skills":
        if set(args)-{"skill_ids","versions","context_refs"}:raise Invalid("Unexpected fields.")
        if tid is None:
            if args:raise Invalid("Task required for resolution.")
            s=registry.skills()
            return {"manifests":[{"manifest":s.manifests[id],"bundle_digest":s.hashes[id]} for id in s.list()],"authority":False}
        t=p.task(tid);return resolve_skills(p,t,registry,args.get("skill_ids",[]),args.get("versions"),args.get("context_refs",[]),classification_limit(p,t),now)
    t=p.task(tid)
    if kind=="instructions":
        if args:raise Invalid("No arbitrary instruction paths.")
        return inspect_instructions(project,p,t)
    if kind=="context":return compile_preview(store,p,t,args)
    if kind in ("memory","packet"):
        if set(args)!={"ref"} or not isinstance(args["ref"],str):raise Invalid("Explicit ref required.")
        r=ref(p,args["ref"],tid,"memory-item" if kind=="memory" else "context-packet")
        if kind=="memory":return {"memory_ref":r["record_id"],"revision":r["revision"],"status":"proposed","expires_at":r["expires_at"],"content":visible_memory(p,r,now),"authority":False}
        days=project.policy["retention_days"]["context_packets"]
        if instant(now)>=instant(r["created_at"])+timedelta(days=days):raise Denied("Context retention expired.","MODE_MUTATION_DENIED")
        invalid=[]
        for e in r["entries"]:
            if e["status"]=="included" and e["source_ref"] in p.records:
                val,_=safe_source(p,p.records[e["source_ref"]],now)
                if val is None or digest(val)!=e["digest"]:invalid.append(e["source_ref"])
        return {"packet":r,"invalidated_source_refs":invalid,"historical_manifest_only":True,"authority":False,"warning":"Historical manifest only; compile fresh context, no payload reconstruction."}
    raise Invalid("Unknown inspection kind.")
