"""Read-only Phase 4 inspection and catalog views. No raw invocation authority."""
from ..domain.errors import Invalid,Denied,AserfError
from ..domain.jsoncodec import digest
from ..domain.governance import current_scope,requirements
from ..domain.verification import COMMAND,ARGV,command_manifest,validate_command,baseline,changes,pending
from ..infrastructure.governance_store import GovernanceStore
from ..infrastructure.repository import observe_repository
from ..infrastructure.synthetic_runner import executable_binding

READ_REPO=frozenset(("command.list","command.preview","verify.status"))
from ..domain.synthetic_application import COMMAND as APP_COMMAND

def read_catalog(tool,args,project,registry,tid):
    p=GovernanceStore(project,registry).view()
    if tool=="command.list":
        if tid is not None:raise Invalid("Command listing does not accept task.")
        profiles=args["profile_ids"]
        if len(profiles)!=len(set(profiles)) or not set(profiles)<=registry.profiles:raise Invalid("Unknown or duplicate profile.")
        allow=profiles==["generic"] and project.config["profiles"]==["generic"] and bool(project.policy["allowed_command_ids"]) and args.get("mode","IMPLEMENT")=="IMPLEMENT" and args.get("risk","R2")=="R2"
        command_manifest(registry,APP_COMMAND if APP_COMMAND in project.policy["allowed_command_ids"] else COMMAND)
        return {"command_ids":project.policy["allowed_command_ids"] if allow else []},["Synthetic only; allowlist is not execution authority. No general native commands."]
    t=p.task(tid)
    if tool=="command.preview":
        if args["command_id"] not in (COMMAND,APP_COMMAND):raise Denied("Unknown command.","COMMAND_UNKNOWN")
        if args["cwd_ref"]!=".":raise Denied("Caller-selected working directories prohibited.")
        if args["command_id"]==APP_COMMAND:
            if args["args"]!={}:raise Invalid("Closed application arguments must be empty.")
        else:validate_command(args["args"])
        cmd=command_manifest(registry,args["command_id"])
        summary={"task":tid,"revision":t["revision"],"policy":project.policy_digest,"command":cmd,"args":args["args"],"enabled":args["command_id"] in project.policy["allowed_command_ids"],"actual_cwd":"isolated-empty-root"}
        return {"preview_ref":digest(summary),"decision_ref":digest({"preview":summary,"authority":False}),"argv_redacted":[cmd["executable"],*cmd["argv_template"]]},["Transient synthetic-only proposal; policy and sandbox rechecked at governed execution. No approval or process."]
    if tool=="verify.status":
        plan=p.ref(args["plan_ref"],tid,"plan")
        if t["plan_ref"]!=plan["record_id"]:raise Denied("Plan is not current.")
        runs=p.family(tid,"verification-run");refs=[r["record_id"] for r in runs]
        stale=[r["record_id"] for r in runs if r["plan_digest"]!=plan["digest"]]
        # A synthetic self-test is never a required application acceptance check.
        return {"run_refs":refs,"stale_refs":stale,"required_not_run":plan["verification_ids"],"aggregate_outcome":"not_run"},["Synthetic results never satisfy application acceptance. Scope freshness not certified."]
    raise Invalid("Unknown Phase 4 read operation.")
def application_run_status(store,p,t,run):
    """Current closed-fixture provenance, separate from arbitrary criterion acceptance."""
    from ..domain.governance import live_approval
    from ..domain.delivery import age_current
    from ..infrastructure.application_fixture import observe_application
    inv=p.ref(run["invocation_ref"],t["task_id"],"invocation")
    if run["command_id"]!=APP_COMMAND or inv["command_id"]!=APP_COMMAND:return {"status":"unknown","reason":"NOT_CLOSED_APPLICATION_RUN"}
    scan=store._scan()
    matches=[r.data for _,r,_ in scan.requests.values() if r.data.get("invocation_ref")==inv["record_id"] and "application" in r.data and "subject_digest" in r.data]
    if len(matches)!=1 or matches[0]["subject_digest"]!=inv["input_digest"]:return {"status":"unknown","reason":"PENDING_PROVENANCE_MISSING"}
    prior=matches[0];project=store.project
    if run["check_outcome"] not in ("pass","fail") or run["execution_status"] not in ("success","failed"):
        return {"status":"unknown","reason":"NO_CONCLUSIVE_NATIVE_RESULT"}
    if store._pending()[0] or store._pending()[1]:return {"status":"unknown","reason":"UNRESOLVED_LOCAL_STATE"}
    try:
        # Re-read current projection to avoid claiming freshness using an older caller view.
        current=scan.projection.task(t["task_id"])
        if current["revision"]!=t["revision"]:return {"status":"stale","reason":"TASK_CHANGED"}
        app=observe_application(project,p,t)
        repo=observe_repository(project,p,t)
        plan=p.ref(t["plan_ref"],t["task_id"],"plan")
        app_approval=live_approval(p,t,project.policy_digest,store.clock.now(),project.policy["max_approval_hours"])
        if (app!=prior["application"] or digest(repo)!=prior["repository_digest"] or plan["digest"]!=run["plan_digest"] or
            app_approval["record_id"] not in inv["approval_refs"] or not age_current(store.clock.now(),run["ended_at"])):
            return {"status":"stale","reason":"APPLICATION_OR_AUTHORITY_DRIFT"}
    except AserfError:return {"status":"stale","reason":"APPLICATION_OR_AUTHORITY_DRIFT"}
    return {"status":"current","reason":"EXACT_CLOSED_FIXTURE_CURRENT","checked_source_digest":app["working_digest"],
            "scope_status":app["scope_status"],"test_outcome":run["check_outcome"]}

def inspect_local(project,registry,kind,tid,args):
    if not isinstance(args,dict):raise Invalid("Inspection requires object.")
    store=GovernanceStore(project,registry);p=store.view()
    if kind=="commands":
        if tid is not None or args:raise Invalid("Command inventory needs no task or args.")
        from ..infrastructure.application_runner import application_binding
        app=APP_COMMAND in project.policy["allowed_command_ids"]
        return {"catalog":[command_manifest(registry,APP_COMMAND if app else COMMAND)],"enabled":project.policy["allowed_command_ids"],"executable_binding":application_binding() if app else executable_binding(),"authority":False,
                "warning":"Availability of executable binding alone is not proof of isolation. No application commands."}
    t=p.task(tid)
    if kind=="synthetic-application-run":
        if set(args)!={"ref"}:raise Invalid("Exact native run reference required.")
        run=p.ref(args["ref"],tid,"verification-run")
        if run["command_id"]!=APP_COMMAND:raise Denied("Not a closed application fixture run.")
        return {"run":run,"validation":application_run_status(store,p,t,run),"authority":False,"application_verified":False}
    if kind=="synthetic-application":
        if args:raise Invalid("Closed application fixture inspection accepts no arguments.")
        from ..infrastructure.application_fixture import observe_application
        return {"assessment":observe_application(project,p,t),"authority":False,"persisted":False,"application_verified":False}
    if kind=="repository":
        if args:raise Invalid("Repository observation uses exact current scope only.")
        return {"observation":observe_repository(project,p,t),"authority":False,"persisted":False,"warning":"Bounded Git/index and scoped bytes; outside-scope modifications unknown."}
    if kind=="repository-diff":
        if set(args)!={"baseline_ref"}:raise Invalid("Explicit baseline required.")
        old,e=baseline(p,t,args["baseline_ref"]);o=observe_repository(project,p,t);delta,status=changes(old,o,e,o)
        return {"baseline_ref":old["record_id"],"current_observation_digest":digest(o),"changes":delta,"scope_status":status,"persisted":False,"authority":False}
    if kind=="verification-trace":
        if set(args)!={"plan_ref"}:raise Invalid("Explicit plan ref required.")
        plan=p.ref(args["plan_ref"],tid,"plan")
        if plan["record_id"]!=t["plan_ref"]:raise Denied("Plan is not current.")
        rows=[]
        for req in requirements(p,t):
            for criterion in req["acceptance_criteria"]:
                cid=criterion["criterion_id"]
                steps=[s["step_id"] for s in plan["steps"] if req["record_id"] in s["requirement_refs"] and cid in s["verification_ids"]]
                rows.append({"requirement_ref":req["record_id"],"criterion_ref":cid,"plan_step_refs":steps,"outcome":"not_run","evidence_refs":[]})
        runs=[{"run_ref":r["record_id"],"outcome":r["check_outcome"],"evidence_refs":r["evidence_refs"],"current_plan":r["plan_digest"]==plan["digest"]} for r in p.family(tid,"verification-run")]
        return {"plan_ref":plan["record_id"],"criteria":rows,"synthetic_runs":runs,"authority":False,"warning":"Synthetic runs intentionally not linked to acceptance criteria."}
    if kind=="invocation":
        if set(args)!={"ref"}:raise Invalid("Explicit invocation ref required.")
        inv=p.ref(args["ref"],tid,"invocation")
        run=p.ref(inv["receipt_ref"],tid,"verification-run") if inv["receipt_ref"] else None
        return {"invocation":inv,"run":run,"evidence":[p.ref(x,tid,"evidence") for x in run["evidence_refs"]] if run else [],"outcome_uncertain":inv["status"] in ("pending","started","unknown"),"authority":False}
    raise Invalid("Unknown Phase 4 inspection.")
