"""Schema-bound checkpoint, explicit safe-state resume, and reference-only handoff."""
from __future__ import annotations
from datetime import timedelta
from .errors import AserfError,Invalid,Denied,Conflict,Integrity
from .jsoncodec import canonical_bytes,digest,subject_digest
from .governance import (base,update_task,Outcome,SYSTEM,TERMINAL,current_scope,
    freshness,instant,utc,live_approval,plan_validate,requirements)
from .context import (owner,kind_of,memories,memory_status,safe_source,
    bounded_ids,validate_report,risky)
from .verification import validate_repository,repo_snapshot,pending

ACTIONS={"checkpoint.create","task.resume","handoff.create"}
SAFE_STATES={"DISCOVERY","PLANNING","AWAITING_APPROVAL","APPROVED"}
TRACKED_KINDS={"scope","plan","requirement","decision","approval","invocation","verification-run","evidence","memory-item","context-packet","policy-decision","review","finding","trace-link","completion"}
REASONS={"manual","interruption","context-switch","planned-pause"}
MAX_REFS=256
MAX_HANDOFF=65536

def validate_args(action,args):
    fields={"checkpoint.create":{"suspend","reason_code"},"task.resume":{"checkpoint_ref","target_state"},"handoff.create":{"checkpoint_ref","classification","max_bytes"}}
    if not isinstance(args,dict) or set(args)!=fields[action]:raise Invalid("Closed continuity proposal fields required.")
    if action=="checkpoint.create":
        if type(args["suspend"]) is not bool or args["reason_code"] not in REASONS:raise Invalid("Explicit suspend flag and controlled reason code required.")
    else:
        bounded_ids([args["checkpoint_ref"]])
        if action=="task.resume" and args["target_state"] not in SAFE_STATES:raise Denied("Only implemented non-executing resume states admitted.")
        if action=="handoff.create":
            if args["classification"]!="INTERNAL":raise Denied("Reference-only handoff requires INTERNAL classification.","DATA_CLASSIFICATION_DENIED")
            if type(args["max_bytes"]) is not int or not 1024<=args["max_bytes"]<=MAX_HANDOFF:raise Invalid("Handoff budget must be 1024–65536 bytes.")

def task_records(p,t):
    rows=sorted((r for r in p.records.values() if owner(r)==t["task_id"] and kind_of(r) in TRACKED_KINDS),key=lambda r:r["record_id"])
    if len(rows)>MAX_REFS:raise Invalid("Checkpoint reference bound exceeded.","INPUT_LIMIT")
    if any(risky(r["record_id"]) for r in rows):raise Denied("Possibly sensitive record reference; checkpoint denied.","DATA_CLASSIFICATION_DENIED")
    return rows

def dynamic_status(p,t,now,policy,registry):
    rows=task_records(p,t)
    mem={r["record_id"]:memory_status(p,r,now) for r in rows if kind_of(r)=="memory-item"}
    packets={}
    for r in rows:
        if kind_of(r)!="context-packet":continue
        age=instant(now)-instant(r["created_at"])
        status="historical-only"
        if age<timedelta(0) or age>=timedelta(days=policy["retention_days"]["context_packets"]):status="expired"
        elif any(e["status"]=="included" and e["source_ref"] in p.records and kind_of(p.records[e["source_ref"]])!="task" and
                 (safe_source(p,p.records[e["source_ref"]],now)[0] is None or digest(safe_source(p,p.records[e["source_ref"]],now)[0])!=e["digest"]) for e in r["entries"]):status="stale"
        packets[r["record_id"]]=status
    a=p.latest(t["task_id"],"approval")
    approval=None
    if a:
        state=a["status"]
        if state=="granted":
            try:live_approval(p,t,digest(policy),now,policy["max_approval_hours"]);state="current"
            except AserfError:state="stale"
        approval={"ref":a["record_id"],"digest":digest(a),"status":state}
    return {"memory_statuses":mem,"packet_statuses":packets,"approval":approval,"skill_bundle_digest":digest(registry.skills().hashes)}

def validate_observation(obs,p,t,policy,registry,now,root):
    if not isinstance(obs,dict) or set(obs)!={"instructions","repository","repository_status","dynamic"}:raise Integrity("Continuity observation invalid.")
    validate_report(obs["instructions"],p,t)
    repo=obs["repository"];status=obs["repository_status"]
    if repo is not None:
        if status!="bounded" or obs["instructions"]["warnings"]:raise Integrity("Repository observed despite unresolved instruction status.")
        validate_repository(repo,p,t,root)
        if repo["instruction_digest"]!=obs["instructions"]["digest"]:raise Integrity("Repository/instruction binding differs.")
    elif status not in ("no-scope","instructions-unresolved","unavailable"):raise Integrity("Invalid incomplete observation status.")
    if (status=="no-scope")!=(t["scope_ref"] is None) or (status=="instructions-unresolved" and not obs["instructions"]["warnings"]):raise Integrity("Incomplete observation reason mismatch.")
    if obs["dynamic"]!=dynamic_status(p,t,now,policy,registry):raise Conflict("Memory/context/approval eligibility changed.")

def stored_manifest(checkpoint,prior_receipts):
    candidates=[r["manifest"] for r in prior_receipts if r.get("checkpoint_ref")==checkpoint["record_id"] and "manifest" in r]
    if len(candidates)!=1 or digest(candidates[0])!=checkpoint["manifest_digest"]:raise Integrity("Checkpoint manifest is missing or mismatched.")
    return candidates[0]

def manifest_for(p,t,after,obs,policy,root,sequence,previous,snapshot_ref,origin,reason,inherited=()):
    rows=task_records(p,t)
    s=current_scope(p,t) if t["scope_ref"] else None
    plan=p.ref(t["plan_ref"],t["task_id"],"plan") if t["plan_ref"] else None
    repo=obs["repository"]
    blocked=set(inherited)
    if t["risk"] in ("R3","R4") or t["risk"] in policy["blocked_risks"]:blocked.add("RISK_NOT_ADMITTED")
    if s is None:blocked.add("SCOPE_MISSING")
    elif s["classification_limit"]!="INTERNAL" or not {"read_workspace","write_aserf_state"}<=set(s["allowed_operations"]):blocked.add("CONTINUITY_SCOPE_INCOMPLETE")
    if obs["instructions"]["warnings"]:blocked.add("INSTRUCTIONS_UNRESOLVED")
    if not repo:blocked.add("REPOSITORY_UNKNOWN")
    elif repo["omitted"] or repo["directory"]["warnings"] or any(r["digest"] is None for r in repo["manifest"]):blocked.add("REPOSITORY_OMISSIONS")
    elif not freshness(p,t,[{**r,"kind":"unknown"} for r in repo["manifest"]]):blocked.add("SCOPE_DRIFT")
    if pending(p):blocked.add("INVOCATION_PENDING")
    if origin not in SAFE_STATES:blocked.add("RESUME_STATE_UNAVAILABLE")
    if obs["dynamic"]["approval"] and obs["dynamic"]["approval"]["status"]=="stale":blocked.add("APPROVAL_STALE")
    if origin=="APPROVED" and (not obs["dynamic"]["approval"] or obs["dynamic"]["approval"]["status"]!="current"):blocked.add("APPROVAL_MISSING_OR_STALE")
    if origin in ("AWAITING_APPROVAL","APPROVED") and not plan:blocked.add("PLAN_MISSING")
    required=sorted(c["criterion_id"] for r in requirements(p,t) for c in r["acceptance_criteria"] if c["required"])
    if any(risky(x) for x in required):raise Denied("Possibly sensitive criterion reference; checkpoint denied.","DATA_CLASSIFICATION_DENIED")
    evidence=[r["record_id"] for r in rows if kind_of(r)=="evidence"]
    return {"schema":"aserf.local-checkpoint-manifest/v1","project_id":t["project_id"],"task_id":t["task_id"],"root_fingerprint":root,
            "task_revision":after["revision"],"state":after["state"],"mode":t["mode"],"risk":t["risk"],"resume_origin":origin,
            "task_digest":digest(after),"scope_ref":t["scope_ref"],"scope_digest":s["digest"] if s else None,
            "plan_ref":t["plan_ref"],"plan_digest":plan["digest"] if plan else None,"policy_digest":digest(policy),
            "ledger_sequence":sequence+1,"previous_commit_digest":previous,"snapshot_ref":snapshot_ref,
            "repository_status":obs["repository_status"],"repository_digest":digest(repo) if repo else None,
            "instruction_digest":obs["instructions"]["digest"],"dynamic":obs["dynamic"],
            "records":[{"ref":r["record_id"],"kind":kind_of(r),"revision":r["revision"],"digest":digest(r)} for r in rows],
            "required_not_run":required,"evidence_refs":evidence,"pending_invocations":sorted(x["record_id"] for x in pending(p,t["task_id"])),
            "pending_actions":["RECOMPILE_FRESH_CONTEXT","REVIEW_REQUIRED_CRITERIA","NO_AUTOMATIC_EXECUTION"],"blocked_reasons":sorted(blocked),
            "reason_code":reason,"classification":"INTERNAL","authority":False}

def resume_report(p,t,cp,man,obs,policy,registry,now,root):
    validate_observation(obs,p,t,policy,registry,now,root)
    reasons=set(man["blocked_reasons"])
    if cp["project_id"]!=t["project_id"] or cp["task_id"]!=t["task_id"] or man["root_fingerprint"]!=root or man["policy_digest"]!=digest(policy):reasons.add("IDENTITY_OR_POLICY_CHANGED")
    if cp["task_revision"]!=t["revision"] or man["task_digest"]!=digest(t):reasons.add("TASK_REVISION_CHANGED")
    if t["state"]!="PAUSED" or cp["state"]!="PAUSED":reasons.add("TASK_NOT_PAUSED")
    if p.latest(t["task_id"],"checkpoint")!=cp:reasons.add("CHECKPOINT_SUPERSEDED")
    if instant(now)<instant(cp["created_at"]) or instant(now)>=instant(cp["created_at"])+timedelta(days=policy["retention_days"]["checkpoints"]):reasons.add("CHECKPOINT_EXPIRED")
    if man["resume_origin"]!=p.pause_origin.get(t["task_id"]) or man["resume_origin"] not in SAFE_STATES:reasons.add("RESUME_STATE_UNAVAILABLE")
    if not any(e["from"]=="PAUSED" and e["to"]==man["resume_origin"] and "G11" in e["guards"] for e in registry.workflows()["templates"][t["mode"]]):reasons.add("RESUME_EDGE_UNAVAILABLE")
    current=manifest_for(p,t,t,obs,policy,root,0,None,cp["snapshot_ref"],man["resume_origin"],"manual")
    reasons.update(current["blocked_reasons"])
    for field,code in (("scope_ref","SCOPE_CHANGED"),("scope_digest","SCOPE_CHANGED"),("plan_digest","PLAN_CHANGED"),("repository_digest","REPOSITORY_CHANGED"),("instruction_digest","INSTRUCTIONS_CHANGED"),("records","REFERENCES_CHANGED"),("dynamic","CONTEXT_OR_AUTHORITY_CHANGED")):
        if current[field]!=man[field]:reasons.add(code)
    if man["resume_origin"] in ("AWAITING_APPROVAL","APPROVED") and t["plan_ref"]:
        try:plan_validate(p,t,p.ref(t["plan_ref"],t["task_id"],"plan"),digest(policy))
        except AserfError:reasons.add("PLAN_CHANGED")
    return {"checkpoint_ref":cp["record_id"],"resume_eligible":not reasons,"reason_codes":sorted(reasons),"target_state":man["resume_origin"],"authority":False,"fresh_context_required":True}

def phase5_reduce(p,i,*,token,now,obs,policy,pd,root,registry,sequence,previous,prior_receipts):
    a=i["action"];args=i["args"];validate_args(a,args);t=p.task(i["task_id"]);tid=t["task_id"];pid=t["project_id"];rid=lambda k:k+"-"+token
    if t["revision"]!=i["expected_revision"]:raise Conflict("Task revision changed.")
    if t["state"] in TERMINAL:raise Denied("Terminal task cannot resume or create continuation.")
    if t["risk"] in ("R3","R4") or t["risk"] in policy["blocked_risks"]:raise Denied("High-risk continuity unavailable.")
    if t["scope_ref"] and ("write_aserf_state" not in current_scope(p,t)["allowed_operations"] or current_scope(p,t)["classification_limit"]!="INTERNAL"):raise Denied("Checkpoint requires INTERNAL write scope.")
    validate_observation(obs,p,t,policy,registry,now,root)
    old=None;oldman=None
    if a!="checkpoint.create":
        old=p.ref(args["checkpoint_ref"],tid,"checkpoint");oldman=stored_manifest(old,prior_receipts)
        if a=="task.resume":
            r=resume_report(p,t,old,oldman,obs,policy,registry,now,root)
            if not r["resume_eligible"] or args["target_state"]!=r["target_state"]:raise Denied("Checkpoint cannot resume: "+",".join(r["reason_codes"] or ["TARGET_MISMATCH"]),"MODE_MUTATION_DENIED")
            after=update_task(t,now,state=args["target_state"])
            registry.validate("task",after)
            return Outcome([after],{"task_ref":after["record_id"],"revision":after["revision"],"transition_ref":rid("ev"),"resumed_from":old["record_id"],"fresh_context_required":True},after["record_id"])
        if old["task_revision"]!=t["revision"] or p.latest(tid,"checkpoint")!=old or oldman["task_digest"]!=digest(t):raise Conflict("Handoff needs current checkpoint.")
        if not instant(old["created_at"])<=instant(now)<instant(old["created_at"])+timedelta(days=policy["retention_days"]["checkpoints"]):raise Denied("Checkpoint retention expired; capture a fresh checkpoint.")
    suspend=a=="checkpoint.create" and args["suspend"]
    origin=p.pause_origin.get(tid) if t["state"]=="PAUSED" else t["state"]
    if suspend and t["state"]!="PAUSED":
        edge=next((e for e in registry.workflows()["templates"][t["mode"]] if e["from"]==t["state"] and e["to"]=="PAUSED" and "G10" in e["guards"]),None)
        if not edge:raise Denied("No permitted pause edge for current state.")
    after=update_task(t,now,state="PAUSED" if suspend else t["state"])
    repo=obs["repository"]
    sn=repo_snapshot(repo,t,rid("continuity-snapshot"),now) if repo else {**base("snapshot",pid,tid,rid("continuity-snapshot"),now,actor=SYSTEM),"root_fingerprint":root,"head_commit":None,"branch":None,"manifest":[],"omitted":[],"completeness":"unknown","observed_at":now}
    if not repo:sn["digest"]=subject_digest(sn,"digest")
    inherited=[]
    if oldman:
        inherited=list(oldman["blocked_reasons"])
        if oldman["repository_digest"]!=(digest(repo) if repo else None) or oldman["instruction_digest"]!=obs["instructions"]["digest"] or oldman["dynamic"]!=obs["dynamic"]:inherited.append("HANDOFF_BASELINE_CHANGED")
    man=manifest_for(p,t,after,obs,policy,root,sequence,previous,sn["record_id"],origin,args["reason_code"] if a=="checkpoint.create" else "manual",inherited)
    cp={**base("checkpoint",pid,tid,rid("checkpoint"),now,actor=SYSTEM),"task_revision":after["revision"],"snapshot_ref":sn["record_id"],"plan_digest":man["plan_digest"],"scope_digest":man["scope_digest"],"policy_digest":pd,"ledger_sequence":sequence+1,"state":after["state"],"evidence_refs":man["evidence_refs"],
        "approval_refs":[man["dynamic"]["approval"]["ref"]] if man["dynamic"]["approval"] else [],"pending_invocations":man["pending_invocations"],"pending_actions":man["pending_actions"]+man["blocked_reasons"],"manifest_digest":digest(man)}
    records=[sn,cp];data={"checkpoint_ref":cp["record_id"],"manifest_digest":cp["manifest_digest"],"manifest":man,"state":after["state"],"resume_possible_in_scope":not man["blocked_reasons"] and after["state"]=="PAUSED"};primary=cp["record_id"]
    if a=="handoff.create":
        h={**base("handoff",pid,tid,rid("handoff"),now,actor=SYSTEM),"checkpoint_ref":cp["record_id"],"current_state":after["state"],"requirements_refs":[r["record_id"] for r in requirements(p,t)],"evidence_refs":cp["evidence_refs"],"pending_actions":cp["pending_actions"],"limitations":["reference-only","no-raw-context","no-application-verification","fresh-context-required","no-authority"],"artifact_ref":rid("handoff-artifact"),"classification":"INTERNAL"}
        raw=canonical_bytes(h)
        art={**base("artifact",pid,tid,rid("handoff-artifact"),now,actor=SYSTEM),"task_ref":tid,"kind":"handoff-json","media_type":"application/json","relative_ref":f".aserf/runtime/commits/{sequence+1:08d}-{token}/record-02.json","digest":digest(h),"size_bytes":len(raw),"classification":"INTERNAL","retention_until":utc(instant(now)+timedelta(days=policy["retention_days"]["checkpoints"]))}
        del art["task_id"]
        if len(canonical_bytes({"handoff":h,"checkpoint":cp,"manifest":man,"artifact":art}))>args["max_bytes"]:raise Invalid("Reference-only handoff exceeds explicit budget.","INPUT_LIMIT")
        records.extend([h,art]);data.update(handoff_ref=h["record_id"],artifact_ref=art["record_id"]);primary=h["record_id"]
    records.append(after)
    for r in records:registry.validate(kind_of(r),r)
    return Outcome(records,data,primary)
