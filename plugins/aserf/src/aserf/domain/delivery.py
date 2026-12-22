"""Phase 5B: deterministic review, trace, and metadata-only planning delivery.

Only a closed, objectively checkable PLAN_ONLY deliverable is eligible to complete.
No caller-provided outcomes, claims of independent identity, or application pass.
The history is replayed with its original observation and decision time.
"""
from __future__ import annotations
from datetime import timedelta
from .errors import AserfError, Invalid, Denied, Conflict, Integrity
from .jsoncodec import digest, subject_digest, clone
from .governance import (base, update_task, Outcome, SYSTEM, ACTOR, TERMINAL,
    current_scope, freshness, requirements, plan_validate, live_approval, instant)
from .context import bounded_ids, risky
from .continuity import validate_observation
from .verification import pending, baseline, repo_snapshot

ACTIONS={"review.record","finding.resolve","trace.record","completion.prepare","completion.finalize"}
REQUIREMENT="Produce a scoped planning deliverable with validated plan coverage and unchanged observed scoped files."
CRITERIA={
    "plan-coverage-v1":"Current proposed plan covers every current requirement and required planning criterion.",
    "scoped-baseline-v1":"Observed scoped tracked file bytes and bounded repository metadata match the locally confirmed observation baseline.",
    "local-review-v1":"Current local advisory review exists with no open medium, high or blocker findings."
}
MAX_REVIEW_FINDINGS=4
MAX_TRACE_CRITERIA=100
MAX_EVIDENCE_AGE=timedelta(hours=24)
BLOCKING={"blocker","high","medium"}
LIMITATIONS=["planning-deliverable-only","no-application-mutation-claim","no-application-verification-claim",
             "bounded-repository-not-full-worktree","local-review-independence-unverified","no-managed-authority"]

def validate_args(action,args):
    fields={"review.record":{"changeset_ref","findings"},"finding.resolve":{"finding_ref","review_ref"},"trace.record":{"criterion_ref","review_ref"},
            "completion.prepare":{"review_ref"},"completion.finalize":{"review_ref"}}
    if not isinstance(args,dict) or set(args)!=fields[action]:raise Invalid("Closed delivery proposal fields required.")
    bounded_ids([v for k,v in args.items() if k!="findings"])
    if any(risky(v) for k,v in args.items() if k!="findings"):raise Denied("Sensitive reference not admitted.","DATA_CLASSIFICATION_DENIED")
    if action=="review.record":
        rows=args["findings"]
        if not isinstance(rows,list) or len(rows)>MAX_REVIEW_FINDINGS:raise Invalid("At most four local findings per review.")
        for r in rows:
            if not isinstance(r,dict) or set(r)!={"severity","statement","requirement_refs","evidence_refs"} or r["severity"] not in ("blocker","high","medium","low","info") or not isinstance(r["statement"],str) or not 1<=len(r["statement"].strip())<=1024 or len(r["statement"])>1024:
                raise Invalid("Invalid bounded finding shape.")
            if risky(r["statement"]):raise Denied("Sensitive or instruction-like finding denied.","DATA_CLASSIFICATION_DENIED")
            for k in ("requirement_refs","evidence_refs"):
                bounded_ids(r[k],16)
                if any(risky(v) for v in r[k]):raise Denied("Sensitive reference denied.","DATA_CLASSIFICATION_DENIED")

def task_bound(p,t,policy):
    if t["risk"] in ("R3","R4") or t["risk"] in policy["blocked_risks"]:raise Denied("Higher-risk review authority unavailable.","AUTHORITY_UNVERIFIED")
    s=current_scope(p,t)
    if s["risk"] in ("R3","R4") or s["classification_limit"]!="INTERNAL" or not {"read_workspace","write_aserf_state"}<=set(s["allowed_operations"]):
        raise Denied("Delivery requires local INTERNAL read and metadata write scope.")
    return s

def rows(p,t):
    reqs=requirements(p,t);out=[]
    for r in reqs:
        for c in r["acceptance_criteria"]:
            if risky(c["criterion_id"]):raise Denied("Sensitive criterion reference denied.","DATA_CLASSIFICATION_DENIED")
            out.append((r,c))
    if len(out)>MAX_TRACE_CRITERIA:raise Invalid("Delivery trace exceeds 100 criteria.","INPUT_LIMIT")
    return sorted(out,key=lambda v:v[1]["criterion_id"])

def current_plan(p,t,pd):
    if not t["plan_ref"]:return None
    plan=p.ref(t["plan_ref"],t["task_id"],"plan")
    try:plan_validate(p,t,plan,pd)
    except AserfError:return None
    return plan

def objective_contract(p,t):
    rr=requirements(p,t)
    if t["mode"]!="PLAN_ONLY" or len(rr)!=1:return False
    r=rr[0];cs=r["acceptance_criteria"]
    return (r["kind"]=="constraint" and r["status"]=="proposed" and r["statement"]==REQUIREMENT and len(cs)==len(CRITERIA)
        and {c["evidence_kind"] for c in cs}==set(CRITERIA)
        and all(c["required"] is True and c["statement"]==CRITERIA.get(c["evidence_kind"]) for c in cs))

def age_current(now,then):
    return timedelta(0)<=instant(now)-instant(then)<MAX_EVIDENCE_AGE

def delivery_ages(p,t,now):
    """Bind time-sensitive status into the exact confirmation and prepublication recheck."""
    rows=[]
    for kind in ("evidence","review","trace-link"):
        for r in p.family(t["task_id"],kind):
            rows.append((r["record_id"],age_current(now,r.get("observed_at",r["created_at"]))))
    if len(rows)>256:raise Invalid("Delivery age observation bound exceeded.","INPUT_LIMIT")
    return dict(sorted(rows))

def unique_result(prior,key,ref):
    matches=[x["data"] for x in prior if x["data"].get(key)==ref]
    if len(matches)!=1:raise Integrity("Delivery provenance is absent or ambiguous.")
    return matches[0]

def plan_context_current(p,t,obs,prior):
    # A resumed task must explicitly recompile context with current scope, plan and requirements.
    resumptions=[x["revision"] for x in prior if x["data"].get("resumed_from") in p.records
                and p.records[x["data"]["resumed_from"]].get("task_id")==t["task_id"]]
    if not resumptions:return True
    required=set([t["scope_ref"],t["plan_ref"]]+[r["record_id"] for r in requirements(p,t)])
    latest=p.latest(t["task_id"],"context-packet")
    if latest is None:return False
    packet=next((x for x in prior if x["data"].get("packet_ref")==latest["record_id"]),None)
    if not packet or packet["revision"]<=max(resumptions) or packet["data"]["instruction_digest"]!=obs["instructions"]["digest"]:return False
    included={e["source_ref"] for e in latest["entries"] if e["status"]=="included" and e["freshness"]=="current"}
    return required<=included and obs["dynamic"]["packet_statuses"].get(latest["record_id"])=="historical-only"

def review_binding(p,t,obs,pd,changeset):
    s=current_scope(p,t);plan=p.ref(t["plan_ref"],t["task_id"],"plan") if t["plan_ref"] else None
    return digest({"domain":"aserf.local-delivery-review-binding/v1","project":t["project_id"],"task":t["task_id"],"mode":t["mode"],"risk":t["risk"],
        "scope":s["digest"],"policy":pd,"plan":digest(plan) if plan else None,"requirements":[digest(r) for r in sorted(requirements(p,t),key=lambda r:r["record_id"])],
        "changeset":digest(changeset),"repository":digest(obs["repository"]) if obs["repository"] else None,
        "instructions":obs["instructions"]["digest"],"approval":obs["dynamic"]["approval"],"skills":obs["dynamic"]["skill_bundle_digest"]})

def objective_review(p,t,changeset,obs,policy,pd,now,prior):
    repo=obs["repository"];codes=set();plan=current_plan(p,t,pd);s=current_scope(p,t)
    if repo is None or obs["instructions"]["warnings"]:codes.add("REPOSITORY_OR_INSTRUCTIONS_UNKNOWN")
    elif (not repo["head_commit"] or repo["omitted"] or repo["directory"]["warnings"] or
          not repo["manifest"] or any(r["kind"]!="tracked" for r in repo["manifest"])):codes.add("BOUNDED_OBSERVATION_INCOMPLETE")
    elif not freshness(p,t,[{**r,"kind":"unknown"} for r in repo["manifest"]]):codes.add("SCOPED_BYTES_CHANGED")
    try:
        old,oe=baseline(p,t,changeset["baseline_snapshot_ref"]);cur,ce=baseline(p,t,changeset["current_snapshot_ref"])
        if repo is None or oe["digest"]!=digest(repo) or ce["digest"]!=digest(repo) or changeset["changes"] or changeset["scope_status"]!="unknown":
            codes.add("CHANGESET_OR_BASELINE_NOT_CURRENT")
        if not age_current(now,oe["observed_at"]) or not age_current(now,ce["observed_at"]):codes.add("REPOSITORY_EVIDENCE_EXPIRED")
    except AserfError:
        codes.add("CHANGESET_EVIDENCE_UNKNOWN")
    if plan is None:codes.add("PLAN_NOT_CURRENT")
    if t["mode"]=="PLAN_ONLY" and set(s["allowed_operations"])!={"read_workspace","write_aserf_state"}:codes.add("PLANNING_SCOPE_NOT_READ_ONLY")
    if t["mode"]=="IMPLEMENT":
        try:live_approval(p,t,pd,now,policy["max_approval_hours"])
        except AserfError:codes.add("APPROVAL_NOT_CURRENT")
        codes.add("APPLICATION_ACCEPTANCE_UNAVAILABLE")
    if pending(p):codes.add("INVOCATION_PENDING")
    if not plan_context_current(p,t,obs,prior):codes.add("FRESH_CONTEXT_REQUIRED")
    return sorted(codes)

def review_info(p,t,review,obs,policy,pd,now,prior):
    c=p.ref(review["changeset_ref"],t["task_id"],"changeset")
    data=unique_result(prior,"review_ref",review["record_id"])
    binding=review_binding(p,t,obs,pd,c);checks=objective_review(p,t,c,obs,policy,pd,now,prior)
    ev=p.ref(data["review_evidence_ref"],t["task_id"],"evidence")
    expected=digest({"review":digest(review),"binding":data["review_binding"],"checks":data["automatic_reason_codes"]})
    if ev["source_ref"]!=review["record_id"] or ev["kind"]!="review" or ev["digest"]!=expected:raise Integrity("Review evidence binding invalid.")
    stale=(data["review_binding"]!=binding or not age_current(now,review["created_at"]) or checks!=data["automatic_reason_codes"] or p.latest(t["task_id"],"review")!=review)
    return {"review_ref":review["record_id"],"review_evidence_ref":ev["record_id"],"review_binding":binding,"current":not stale,
        "automatic_reason_codes":checks,"disposition":review["disposition"],"independence_status":review["independence_status"],
        "changeset_ref":c["record_id"],"snapshot_ref":c["current_snapshot_ref"],"authority":False}

def open_blockers(p,t):
    return sorted(r["record_id"] for r in p.family(t["task_id"],"finding") if r["severity"] in BLOCKING and r["status"]!="resolved")

def assess_criterion(p,t,r,c,review,info,obs,pd,now):
    plan=current_plan(p,t,pd)
    steps=[s["step_id"] for s in plan["steps"] if r["record_id"] in s["requirement_refs"] and c["criterion_id"] in s["verification_ids"]] if plan else []
    reason="APPLICATION_OR_CUSTOM_CRITERION_NOT_RUN";status="not_run";ev=[]
    if objective_contract(p,t):
        if not steps:reason="PLAN_STEP_MISSING";status="unknown"
        elif not info["current"]:reason="REVIEW_STALE";status="unknown"
        elif info["automatic_reason_codes"]:reason="OBJECTIVE_REVIEW_BLOCKED";status="fail"
        elif c["evidence_kind"]=="local-review-v1" and (open_blockers(p,t) or review["disposition"]!="advisory"):
            reason="OPEN_FINDINGS_OR_NONADVISORY_REVIEW";status="fail"
        else:
            status="pass";reason="OBJECTIVE_PLANNING_CRITERION_MET";ev=[info["review_evidence_ref"]]
    return {"requirement_ref":r["record_id"],"criterion_ref":c["criterion_id"],"required":c["required"],"plan_step_refs":steps,
        "outcome":status,"reason":reason,"evidence_refs":ev}

def trace_binding(p,t,r,c,info,row):
    return digest({"domain":"aserf.local-trace/v1","task":t["task_id"],"requirement":digest(r),"criterion":c,"review_binding":info["review_binding"],
                   "review":info["review_ref"],"result":row})

def trace_matrix(p,t,review,obs,policy,pd,now,prior):
    info=review_info(p,t,review,obs,policy,pd,now,prior);links=p.family(t["task_id"],"trace-link");out=[]
    for r,c in rows(p,t):
        row=assess_criterion(p,t,r,c,review,info,obs,pd,now)
        link=next((x for x in reversed(links) if x["criterion_ref"]==c["criterion_id"]),None)
        row["trace_ref"]=link["record_id"] if link else None
        b=trace_binding(p,t,r,c,info,{k:v for k,v in row.items() if k!="trace_ref"})
        current=False
        if link:
            d=unique_result(prior,"trace_ref",link["record_id"])
            current=d["trace_binding"]==b and age_current(now,link["created_at"]) and info["current"] and link["review_ref"]==review["record_id"]
        row["trace_current"]=current
        row["recorded_outcome"]=link["outcome"] if link else "not_run"
        row["effective_outcome"]=row["outcome"] if current else "unknown" if link else "not_run"
        out.append(row)
    return info,out

def gate(g,status,reason):return {"gate_id":g,"status":status,"reason":reason}
def delivery_assessment(p,t,review,obs,policy,pd,now,prior,registry,*,final=False):
    info,trace=trace_matrix(p,t,review,obs,policy,pd,now,prior)
    blocker=open_blockers(p,t);contract=objective_contract(p,t)
    required=[x for x in trace if x["required"]];missing=[x["criterion_ref"] for x in required if x["effective_outcome"]!="pass"]
    objective_clear=info["current"] and not info["automatic_reason_codes"]
    plan=current_plan(p,t,pd)
    is_plan=t["mode"]=="PLAN_ONLY"
    verify_ok=bool(required) and not missing
    edge=next((e for e in registry.workflows()["templates"][t["mode"]] if e["from"]==t["state"] and e["to"]==("COMPLETED" if final else "READY_TO_COMPLETE")),None)
    edge_ok=bool(edge and (edge["guards"]==["G09"] if final else edge["guards"]==["G03","G13"]))
    mode_ok=is_plan and edge_ok and contract
    core_ok=mode_ok and objective_clear and review["disposition"]=="advisory" and not blocker and verify_ok and plan is not None and not pending(p)
    # Bind readiness to immutable subject, not task revision (which changes when entering READY);
    # the separate prepared receipt below requires exact current task revision.
    binding=digest({"domain":"aserf.delivery-gate/v1","review":info["review_binding"],"review_ref":review["record_id"],"trace":trace,
        "findings":[digest(r) for r in p.family(t["task_id"],"finding")],"pending":[r["record_id"] for r in pending(p)],"contract":contract})
    prepared=False
    if final:
        ready=[x for x in prior if x["data"].get("delivery_ready") is True and x["data"].get("task_id")==t["task_id"]]
        prepared=bool(ready and ready[-1]["revision"]==t["revision"] and ready[-1]["data"].get("delivery_binding")==binding)
    ok=core_ok and (prepared if final else True)
    gates=[gate("G02","pass" if objective_clear else "unknown","CURRENT_BOUNDED_OBSERVATION" if objective_clear else "OBSERVATION_OR_REVIEW_NOT_CURRENT"),
           gate("G03","pass" if plan else "fail","PLAN_VALIDATED" if plan else "PLAN_MISSING_OR_STALE"),
           gate("G13","pass" if is_plan and contract and objective_clear and verify_ok and not blocker else "fail","PLANNING_DELIVERABLE_ONLY" if is_plan and contract and objective_clear and verify_ok and not blocker else "DELIVERABLE_CRITERIA_NOT_SATISFIED"),
           gate("local-review","pass" if objective_clear and not blocker and review["disposition"]=="advisory" and is_plan else "fail","LOCAL_ADVISORY_ONLY" if objective_clear and not blocker and review["disposition"]=="advisory" and is_plan else "BLOCKING_FINDINGS_OR_REVIEW_UNAVAILABLE"),
           gate("local-edge","pass" if mode_ok else "fail","ADMITTED_PLANNING_EDGE" if mode_ok else "MODE_OR_EDGE_NOT_ADMITTED"),
           gate("G09",("pass" if ok else "fail") if final else "not_applicable",("EXACT_READY_BINDING" if ok else "FINAL_GATE_NOT_SATISFIED") if final else "FINAL_GATE_REQUIRES_SEPARATE_CONFIRMATION")]
    if is_plan:
        gates.extend(gate(x,"not_applicable","NO_APPLICATION_VERIFICATION_OR_IMPLEMENTATION_CLAIM") for x in ("G06","G07","G08","G14"))
    else:
        gates.extend([gate("G06","unknown","FULL_SCOPE_CHANGE_ASSESSMENT_NOT_AVAILABLE"),gate("G07","fail","APPLICATION_EVIDENCE_NOT_RUN"),
            gate("G08","unknown","INDEPENDENT_REVIEW_UNVERIFIED"),gate("G14","unknown","APPLICATION_VERIFICATION_NOT_ADMITTED")])
        if t["mode"]=="IMPLEMENT":gates.append(gate("G04","fail" if "APPROVAL_NOT_CURRENT" in info["automatic_reason_codes"] else "unknown","PLAN_APPROVAL_NOT_APPLICATION_AUTHORITY"))
    return {"task_id":t["task_id"],"mode":t["mode"],"task_revision":t["revision"],"review":info,"criteria":trace,
            "missing_criteria":missing,"open_blocking_findings":blocker,"objective_contract":contract,"delivery_binding":binding,
            "gate_results":gates,"eligible":ok,"application_verified":False,"authority":False}

def evidence_status(p,t,e,obs,policy,pd,now,prior,snapshot_ref):
    p.ref(snapshot_ref,t["task_id"],"snapshot")
    if e["classification"]!="INTERNAL" or e["validity"]!="valid":return "unknown"
    if not age_current(now,e["observed_at"]):return "stale"
    repo=obs["repository"]
    if repo is None or repo["omitted"] or repo["directory"]["warnings"] or any(x["digest"] is None for x in repo["manifest"]):return "unknown"
    if e["snapshot_ref"]!=snapshot_ref:return "stale"
    if e["kind"]=="snapshot":
        return "valid" if e["digest"]==digest(repo) and e["source_ref"]==snapshot_ref and "scope-binding:"+current_scope(p,t)["digest"] in e["limitations"] else "stale"
    if e["kind"]=="command-receipt":
        run=p.ref(e["source_ref"],t["task_id"],"verification-run");plan=current_plan(p,t,pd)
        try:_,old=baseline(p,t,snapshot_ref)
        except AserfError:return "unknown"
        if not plan or run["plan_digest"]!=plan["digest"] or old["digest"]!=digest(repo):return "stale"
        try:live_approval(p,t,pd,now,policy["max_approval_hours"])
        except AserfError:return "stale"
        if run["execution_status"] not in ("success","failed") or run["check_outcome"] not in ("pass","fail") or e["record_id"] not in run["evidence_refs"]:return "unknown"
        return "valid" # authentic current synthetic receipt; never application-criterion evidence
    if e["kind"]=="review":
        review=p.ref(e["source_ref"],t["task_id"],"review")
        info=review_info(p,t,review,obs,policy,pd,now,prior)
        return "valid" if info["current"] and not info["automatic_reason_codes"] else "stale" if not info["current"] else "unknown"
    return "unknown"

def phase5b_reduce(p,i,*,token,now,obs,policy,pd,root,registry,prior):
    a=i["action"];args=i["args"];validate_args(a,args);t=p.task(i["task_id"]);tid=t["task_id"];pid=t["project_id"];rid=lambda k:k+"-"+token
    if i["expected_revision"]!=t["revision"]:raise Conflict("Delivery task revision changed.")
    if t["state"] in TERMINAL:raise Denied("Terminal task cannot be modified.")
    task_bound(p,t,policy)
    if not isinstance(obs,dict) or set(obs)!={"continuity","age_statuses"} or obs["age_statuses"]!=delivery_ages(p,t,now):
        raise Conflict("Delivery evidence age changed or is unverifiable.")
    obs=obs["continuity"];validate_observation(obs,p,t,policy,registry,now,root)
    if pending(p):raise Conflict("Pending invocation must be reconciled before delivery writes.")
    if a=="review.record":
        if t["state"] not in ("DISCOVERY","PLANNING","APPROVED","IMPLEMENTING","VERIFYING","REVIEWING"):raise Denied("Review recording not admitted in current state.")
        c=p.ref(args["changeset_ref"],tid,"changeset");codes=objective_review(p,t,c,obs,policy,pd,now,prior);binding=review_binding(p,t,obs,pd,c)
        findings=[]
        if codes:
            f={**base("finding",pid,tid,rid("automatic-finding"),now,actor=SYSTEM),"review_ref":rid("review"),"severity":"blocker","statement":"Deterministic review blocked: "+",".join(codes),
                "evidence_refs":[],"requirement_refs":[],"status":"open","disposition_ref":None}
            findings.append(f)
        for n,g in enumerate(args["findings"]):
            for ref in g["requirement_refs"]:p.ref(ref,tid,"requirement")
            for ref in g["evidence_refs"]:
                e=p.ref(ref,tid,"evidence")
                if e["classification"]!="INTERNAL":raise Denied("Finding evidence classification not admitted.")
            findings.append({**base("finding",pid,tid,rid("finding-"+str(n)),now,actor=ACTOR),"review_ref":rid("review"),**clone(g),"status":"open","disposition_ref":None})
        refs=[]
        try:_,e=baseline(p,t,c["current_snapshot_ref"]);refs=[e["record_id"]]
        except AserfError:pass
        review={**base("review",pid,tid,rid("review"),now,actor=SYSTEM),"reviewer":{"kind":"system","ref":"aserf-local-delivery-review"},"changeset_ref":c["record_id"],
            "evidence_refs":refs,"finding_refs":[f["record_id"] for f in findings],"disposition":"blocked" if codes else "changes_required" if any(f["severity"] in BLOCKING for f in findings) else "advisory",
            "independence_status":"unverified"}
        ev={**base("evidence",pid,tid,rid("review-evidence"),now,actor=SYSTEM),"kind":"review","source_ref":review["record_id"],"snapshot_ref":c["current_snapshot_ref"],"artifact_ref":None,
            "observed_at":now,"digest":digest({"review":digest(review),"binding":binding,"checks":codes}),"validity":"valid" if not codes else "unknown","classification":"INTERNAL",
            "limitations":["local-advisory-review","independence-unverified","not-application-criterion-evidence"]}
        data={"review_ref":review["record_id"],"review_evidence_ref":ev["record_id"],"review_binding":binding,"automatic_reason_codes":codes,
            "automatic_finding_ref":findings[0]["record_id"] if codes else None,"finding_refs":review["finding_refs"],"disposition":review["disposition"],"independence_status":"unverified"}
        records=[review,ev,*findings,update_task(t,now)];primary=review["record_id"]
    elif a=="finding.resolve":
        if t["state"] not in ("DISCOVERY","PLANNING","APPROVED","IMPLEMENTING","VERIFYING","REVIEWING"):raise Denied("Finding resolution not admitted in current state.")
        f=p.ref(args["finding_ref"],tid,"finding");old=unique_result(prior,"review_ref",f["review_ref"])
        review=p.ref(args["review_ref"],tid,"review");info=review_info(p,t,review,obs,policy,pd,now,prior)
        if (old["automatic_finding_ref"]!=f["record_id"] or f["actor"]!=SYSTEM or f["status"]!="open" or p.order[review["record_id"]]<=p.order[f["record_id"]]
                or not info["current"] or info["automatic_reason_codes"] or review["disposition"]!="advisory"):
            raise Denied("Only an older automatic blocker cleared by a current objective advisory review may resolve. Manual findings need separate verified disposition.")
        fixed={**f,"revision":f["revision"]+1,"status":"resolved","disposition_ref":review["record_id"]}
        records=[fixed,update_task(t,now)];data={"finding_ref":fixed["record_id"],"status":"resolved","disposition_ref":review["record_id"]};primary=fixed["record_id"]
    elif a=="trace.record":
        if t["state"] not in ("DISCOVERY","PLANNING","APPROVED","IMPLEMENTING","VERIFYING","REVIEWING"):raise Denied("Trace recording not admitted in current state.")
        review=p.ref(args["review_ref"],tid,"review");info=review_info(p,t,review,obs,policy,pd,now,prior)
        matches=[(r,c) for r,c in rows(p,t) if c["criterion_id"]==args["criterion_ref"]]
        if len(matches)!=1:raise Denied("Criterion not in current task.")
        r,c=matches[0];row=assess_criterion(p,t,r,c,review,info,obs,pd,now)
        tr={**base("trace-link",pid,tid,rid("trace"),now,actor=SYSTEM),"requirement_ref":r["record_id"],"criterion_ref":c["criterion_id"],
            "plan_step_ref":row["plan_step_refs"][0] if row["plan_step_refs"] else None,"changeset_ref":review["changeset_ref"],"evidence_refs":row["evidence_refs"],
            "review_ref":review["record_id"],"outcome":row["outcome"],"reason":row["reason"]}
        data={"trace_ref":tr["record_id"],"trace_binding":trace_binding(p,t,r,c,info,row),"criterion_ref":c["criterion_id"],"outcome":tr["outcome"],"evidence_refs":tr["evidence_refs"]}
        records=[tr,update_task(t,now)];primary=tr["record_id"]
    else:
        review=p.ref(args["review_ref"],tid,"review");final=a=="completion.finalize"
        report=delivery_assessment(p,t,review,obs,policy,pd,now,prior,registry,final=final);repo=obs["repository"]
        sn=repo_snapshot(repo,t,rid("delivery-snapshot"),now) if repo else {**base("snapshot",pid,tid,rid("delivery-snapshot"),now,actor=SYSTEM),"root_fingerprint":root,"head_commit":None,"branch":None,"manifest":[],"omitted":[],"completeness":"unknown","observed_at":now}
        if repo is None:sn["digest"]=subject_digest(sn,"digest")
        if report["eligible"] and not final:
            records=[sn,update_task(t,now,state="READY_TO_COMPLETE")];data={**report,"delivery_ready":True,"final_snapshot_ref":sn["record_id"]};primary=sn["record_id"]
        else:
            done=report["eligible"] and final
            co={**base("completion",pid,tid,rid("completion"),now,actor=SYSTEM),"mode":t["mode"],"final_snapshot_ref":sn["record_id"],"changeset_ref":review["changeset_ref"],
                "trace_refs":[x["trace_ref"] for x in report["criteria"] if x["trace_ref"]],"review_refs":[review["record_id"]],"outcome":"completed" if done else "blocked","gate_results":report["gate_results"],
                "limitations":LIMITATIONS if done else [*LIMITATIONS,"blocked-no-application-completion"]}
            records=[sn,co,update_task(t,now,state="COMPLETED" if done else t["state"])]
            data={**report,"delivery_ready":False,"completion_ref":co["record_id"],"outcome":co["outcome"],"final_snapshot_ref":sn["record_id"]};primary=co["record_id"]
    for v in records:registry.validate(v["schema"].split(".")[1].split("/")[0],v)
    return Outcome(records,data,primary)
