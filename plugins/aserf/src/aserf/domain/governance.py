"""Pure Phase 2 governance semantics. No process, host, database or app mutation."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID, uuid5
import fnmatch
import re
from .errors import Invalid, Denied, Conflict, Integrity, Unavailable, AserfError
from .jsoncodec import clone, digest, subject_digest
from .path_rules import relative_parts

ACTOR={"kind":"human-local","ref":"local-session"}
SYSTEM={"kind":"system","ref":"aserf-governance"}
RANK={f"R{i}":i for i in range(5)}
CLASSES={"PUBLIC":0,"INTERNAL":1,"CONFIDENTIAL":2,"RESTRICTED":3}
TERMINAL={"COMPLETED","CANCELLED"}
KNOWN_OPS={"read_workspace","write_aserf_state","mutate_application","native_verification",
           "deploy","live_database","external_export"}
DEFAULT_DENIES=(".env",".env.*","**/.env","**/.env.*","**/secrets/**","**/appsettings.Production.json",
                ".aserf",".aserf/**",".git",".git/**","**/.git/**","**/.aserf/**",
                "**/*.pem","**/*.key","**/*.pfx","**/credentials.json","**/id_rsa","**/id_ed25519")
CREATE_NS=UUID("a5e543bf-ba3f-4fb5-96ee-96b3327101c0")
ACTIONS={"task.create","scope.set","requirement.upsert","plan.draft","decision.record",
         "task.transition","approval.grant","approval.deny","approval.revoke","task.pause","task.cancel","policy.record","memory.put","memory.forget","context.capture","repo.capture","repo.diff","verification.prepare","verification.abandon","checkpoint.create","task.resume","handoff.create","review.record","finding.resolve","trace.record","completion.prepare","completion.finalize"}
ACTIONS.update({"fixture.enroll","fixture.revoke","fixture.mutate","fixture.verify","fixture.review","fixture.trace","fixture.ready","fixture.complete","fixture.reconcile"})
OBSERVE_ACTIONS={"scope.set","plan.draft","approval.grant","approval.deny","policy.record"}
def instant(value:str)->datetime:return datetime.fromisoformat(value.replace("Z","+00:00"))
def utc(value:datetime)->str:return value.isoformat(timespec="microseconds").replace("+00:00","Z")
def highest(*risks:str)->str:
    if any(r not in RANK for r in risks):raise Invalid("Unknown risk tier.")
    return max(risks,key=lambda r:RANK[r])
def unique(values:list, label:str)->None:
    if len(values)!=len(set(values)):raise Invalid("Duplicate "+label+".")
def require(condition:bool,message:str,code:str="INVALID_SCHEMA")->None:
    if not condition:raise Invalid(message,code)
def reject(message:str,code:str="MODE_MUTATION_DENIED")->None:raise Denied(message,code)
def approval_needed(code:str,message:str)->None:raise AserfError(code,message,4,"blocked")

def match(pattern:str,path:str)->bool:
    p=pattern.casefold();t=path.casefold()
    # fnmatch does not make **/ match root by itself. Conservative matching.
    return (fnmatch.fnmatchcase(t,p) or (p.startswith("**/") and fnmatch.fnmatchcase(t,p[3:])) or
            (p.endswith("/**") and (t==p[:-3] or t.startswith(p[:-3]+"/"))))
def denied_path(path:str,patterns:list[str]|tuple[str,...])->bool:
    relative_parts(path)
    return any(match(p,path) for p in (*DEFAULT_DENIES,*patterns))
def validate_pattern(p:str)->None:
    if not isinstance(p,str) or not p or len(p)>1024 or p.startswith(("/","\\")) or any(c in p for c in ("\\",":","\x00")) or ".." in p.split("/") or any(ord(c)<32 for c in p):
        raise Invalid("Unsafe denied-path pattern.")

def assess(operation:str,paths:list[str],risk:str="R0",network:bool=False)->tuple[str,list[str]]:
    if operation not in KNOWN_OPS:return "R4",["UNKNOWN_OPERATION"]
    base={"read_workspace":"R0","write_aserf_state":"R1","mutate_application":"R2",
          "native_verification":"R2","deploy":"R4","live_database":"R4","external_export":"R4"}[operation]
    reasons=["RISK_OPERATION"]
    for path in paths:
        relative_parts(path)
        if denied_path(path,[]):base=highest(base,"R3");reasons.append("SENSITIVE_PATH")
        if re.search(r"(?:^|/)(?:auth|security|migrations|billing|secrets|identity|database|infra|deployment)(?:/|[._-]|$)",path,re.I):
            base=highest(base,"R3");reasons.append("SENSITIVE_CHANGE")
    if network:base="R4";reasons.append("NETWORK_DISABLED")
    return highest(base,risk),sorted(set(reasons))

@dataclass
class Projection:
    tasks:dict[str,dict]=field(default_factory=dict)
    records:dict[str,dict]=field(default_factory=dict)
    order:dict[str,int]=field(default_factory=dict)
    pause_origin:dict[str,str]=field(default_factory=dict)
    def task(self,tid:str|None)->dict:
        if tid is None or tid not in self.tasks:raise Denied("Task not found in this project.","POLICY_PROJECT_MISMATCH")
        return self.tasks[tid]
    def ref(self,rid:str,tid:str,kind:str|None=None)->dict:
        r=self.records.get(rid)
        if not r or r.get("task_id")!=tid or (kind and r["schema"]!=f"aserf.{kind}/v1"):
            raise Denied("Record not found in the current task and project.","POLICY_PROJECT_MISMATCH")
        return r
    def family(self,tid:str,kind:str)->list[dict]:
        return sorted([r for r in self.records.values() if r.get("task_id")==tid and r["schema"]==f"aserf.{kind}/v1"],key=lambda x:self.order[x["record_id"]])
    def latest(self,tid:str,kind:str)->dict|None:
        f=self.family(tid,kind);return f[-1] if f else None
    def apply(self,records:list[dict],seq:int,operation:dict)->None:
        seen=set()
        for r in records:
            rid=r["record_id"]
            if rid in seen:raise Integrity("Duplicate record within governance transaction.")
            seen.add(rid)
            prev=self.records.get(rid)
            if prev:
                if any(prev.get(k)!=r.get(k) for k in ("schema","project_id","task_id","task_ref","created_at")) or r["revision"]!=prev["revision"]+1:
                    raise Integrity("Governance record revision/identity invalid.")
            elif r["revision"]!=1:raise Integrity("New governance record must be revision one.")
            if r["schema"]=="aserf.task/v1":
                t=self.tasks.get(r["task_id"])
                if t and t["record_id"]!=rid:raise Integrity("Task record identity changed.")
                if operation["action"] in ("task.pause","checkpoint.create") and t and r["state"]=="PAUSED" and t["state"]!="PAUSED":self.pause_origin[r["task_id"]]=t["state"]
                self.tasks[r["task_id"]]=clone(r)
            self.records[rid]=clone(r);self.order[rid]=seq

# Closed local proposal fields. Full canonical records, actors and authorities are generated, not accepted.
def shape_args(action:str,args:dict)->None:
    if action.startswith("fixture."):
        from .fixture_delivery import validate_args
        validate_args(action,args);return
    if action in ("review.record","finding.resolve","trace.record","completion.prepare","completion.finalize"):
        from .delivery import validate_args
        validate_args(action,args);return
    if action in ("checkpoint.create","task.resume","handoff.create"):
        from .continuity import validate_args
        validate_args(action,args);return
    if action in ("repo.capture","repo.diff","verification.prepare","verification.abandon","verification.finish"):
        from .verification import validate_args
        validate_args(action,args);return
    if action in ("memory.put","memory.forget","context.capture"):
        from .context import validate_args
        validate_args(action,args);return
    required={
        "task.create":{"title","intent","mode","risk"},
        "scope.set":{"allowed_paths","denied_paths","allowed_operations","classification_limit","instructions_reviewed"},
        "requirement.upsert":{"kind","statement","priority","acceptance_criteria"},
        "plan.draft":{"steps","verification_ids","rollback"},
        "decision.record":{"question","alternatives","rationale","selected_option"},
        "task.transition":{"target_state","reason"},"approval.grant":{"expires_in_hours"},
        "approval.deny":{"expires_in_hours"},"approval.revoke":{"approval_ref","reason"},
        "task.pause":{"reason","incomplete"},"task.cancel":{"reason"},
        "policy.record":{"operation","paths","risk","network_required","classification"},
    }
    optional={"scope.set":{"excluded_systems"},"requirement.upsert":{"requirement_ref","source_refs"},
              "decision.record":{"source_refs","supersedes"},"policy.record":{"command_id"}}
    if action not in required or not isinstance(args,dict):raise Invalid("Unknown governance action or malformed arguments.")
    if not required[action]<=args.keys() or not args.keys()<=required[action]|optional.get(action,set()):
        raise Invalid("Governance proposal contains missing or unauthorized fields.")
    def text(k:str,n:int=4096):
        if k in args and (not isinstance(args[k],str) or not args[k].strip() or len(args[k])>n):raise Invalid("Invalid governance text field.")
    def strings(k:str,n:int=128):
        if k in args and (not isinstance(args[k],list) or len(args[k])>n or any(not isinstance(x,str) or not x or len(x)>4096 for x in args[k])):
            raise Invalid("Invalid governance list field.")
    for k in ("title","intent","mode","risk","classification_limit","kind","statement","priority","requirement_ref",
              "rollback","question","rationale","selected_option","supersedes","target_state","reason","approval_ref","operation","classification","command_id"):
        text(k,160 if k=="title" else 4096)
    if "risk" in args and args["risk"] not in RANK:raise Invalid("Unknown risk tier.")
    if "classification" in args and args["classification"] not in CLASSES:raise Invalid("Unknown data classification.")
    for k in ("allowed_paths","denied_paths","allowed_operations","excluded_systems","source_refs","verification_ids","alternatives","paths"):
        strings(k,100)
    for k in ("instructions_reviewed","incomplete","network_required"):
        if k in args and type(args[k]) is not bool:raise Invalid("Invalid governance Boolean field.")
    if "expires_in_hours" in args and (type(args["expires_in_hours"]) is not int or not 1<=args["expires_in_hours"]<=24):
        raise Invalid("Approval lifetime must be an integer from 1 to 24 hours.")
    for k in ("steps","acceptance_criteria"):
        if k in args and (not isinstance(args[k],list) or not 1<=len(args[k])<=100 or any(not isinstance(x,dict) for x in args[k])):
            raise Invalid("Invalid governance structured list.")
    if "steps" in args:
        for x in args["steps"]:
            if set(x)!={"step_id","title","depends_on","affected_paths","requirement_refs","verification_ids"} or any(not isinstance(x[k],list) or any(not isinstance(y,str) for y in x[k]) or len(x[k])>100 for k in ("depends_on","affected_paths","requirement_refs","verification_ids")) or not isinstance(x["step_id"],str) or not isinstance(x["title"],str):
                raise Invalid("Invalid plan step shape.")
    if "acceptance_criteria" in args:
        for x in args["acceptance_criteria"]:
            if set(x)!={"criterion_id","statement","required","evidence_kind"} or any(not isinstance(x[k],str) or not x[k].strip() for k in ("criterion_id","statement","evidence_kind")) or type(x["required"]) is not bool:
                raise Invalid("Invalid acceptance criterion.")

def base(kind:str,pid:str,tid:str,rid:str,now:str,previous:dict|None=None,actor:dict|None=None)->dict:
    return {"schema":f"aserf.{kind}/v1","schema_version":"1.0.0","project_id":pid,"record_id":rid,
            "revision":previous["revision"]+1 if previous else 1,"created_at":previous["created_at"] if previous else now,
            "actor":clone(actor or ACTOR),"task_id":tid}
def update_task(task:dict,now:str,**changes)->dict:
    if instant(now)<instant(task["updated_at"]):raise Conflict("Local clock precedes the current task revision.")
    return {**task,**changes,"revision":task["revision"]+1,"updated_at":now,"actor":ACTOR.copy()}
def current_scope(p:Projection,t:dict)->dict:
    if not t["scope_ref"]:raise AserfError("SCOPE_DRIFT","No current scope and baseline.",5,"conflict")
    return p.ref(t["scope_ref"],t["task_id"],"scope")
def snapshot_for(p:Projection,t:dict)->dict:
    s=current_scope(p,t)
    return p.ref(s["baseline_snapshot_ref"],t["task_id"],"snapshot")
def freshness(p:Projection,t:dict,observations:list|None)->bool:
    if observations is None:return False
    try:return observations==snapshot_for(p,t)["manifest"]
    except AserfError:return False
def assert_fresh(p:Projection,t:dict,obs:list|None)->None:
    if not freshness(p,t,obs):raise AserfError("SCOPE_DRIFT","Scoped baseline missing, incomplete or changed; replan.",5,"conflict")
def requirements(p:Projection,t:dict)->list[dict]:return p.family(t["task_id"],"requirement")
def criteria(p:Projection,t:dict)->tuple[set[str],set[str]]:
    all_ids=set();required=set()
    for r in requirements(p,t):
        for c in r["acceptance_criteria"]:
            if c["criterion_id"] in all_ids:raise Invalid("Duplicate task acceptance criterion.")
            all_ids.add(c["criterion_id"])
            if c["required"]:required.add(c["criterion_id"])
    return all_ids,required

def plan_validate(p:Projection,t:dict,plan:dict,policy_digest:str)->None:
    s=current_scope(p,t);snap=snapshot_for(p,t);req=requirements(p,t)
    if not req or any(r["status"]!="proposed" for r in req):raise Invalid("Current proposed requirements are required.")
    if not (plan["scope_ref"]==s["record_id"] and plan["scope_digest"]==s["digest"] and plan["baseline_snapshot_ref"]==snap["record_id"] and plan["policy_digest"]==policy_digest and plan["risk"]==t["risk"]):
        raise AserfError("SCOPE_DRIFT","Plan does not bind the current scope, risk, policy and baseline.",5,"conflict")
    if plan["digest"]!=subject_digest(plan,"digest"):raise Integrity("Plan digest invalid.")
    steps=plan["steps"];ids=[x["step_id"] for x in steps];unique(ids,"step identity")
    step_map={s["step_id"]:s for s in steps}
    reqids={r["record_id"] for r in req};allc,required=criteria(p,t);covered=set();checks=set()
    for step in steps:
        unique(step["depends_on"],"dependency");unique(step["affected_paths"],"affected path");unique(step["requirement_refs"],"requirement reference");unique(step["verification_ids"],"verification identity")
        if not set(step["depends_on"])<=set(ids) or step["step_id"] in step["depends_on"]:raise Invalid("Invalid plan step dependency.")
        if not set(step["affected_paths"])<=set(s["allowed_paths"]):reject("Plan path exceeds scope.","POLICY_PATH_DENIED")
        if not set(step["requirement_refs"])<=reqids or not set(step["verification_ids"])<=allc:raise Invalid("Plan reference is not current task requirement or criterion.")
        covered.update(step["requirement_refs"]);checks.update(step["verification_ids"])
    visited=set();active=set()
    def visit(i:str)->None:
        if i in active:raise Invalid("Plan dependency cycle.")
        if i in visited:return
        active.add(i)
        for dep in step_map[i]["depends_on"]:visit(dep)
        active.remove(i);visited.add(i)
    for i in ids:visit(i)
    unique(plan["verification_ids"],"verification identity")
    if covered!=reqids or not required<=checks or set(plan["verification_ids"])!=checks or not checks<=allc or not required:
        raise Invalid("Plan must cover every requirement and every required acceptance criterion with planned checks.")
def subject(p:Projection,t:dict,policy_digest:str)->str:
    if not t["plan_ref"]:raise Invalid("A current plan is required.")
    plan=p.ref(t["plan_ref"],t["task_id"],"plan");plan_validate(p,t,plan,policy_digest)
    s=current_scope(p,t);snap=snapshot_for(p,t)
    return digest({"domain":"aserf.approval-subject/v1","project_id":t["project_id"],"task_id":t["task_id"],
       "subject_kind":"plan","subject":{"plan_digest":plan["digest"],"scope_digest":s["digest"],"snapshot_digest":snap["digest"],
       "requirements":[digest(r) for r in sorted(requirements(p,t),key=lambda r:r["record_id"])],
       "mode":t["mode"],"risk":t["risk"]},"policy_digest":policy_digest})
def live_approval(p:Projection,t:dict,policy_digest:str,now:str,max_hours:int)->dict:
    sd=subject(p,t,policy_digest);a=p.latest(t["task_id"],"approval")
    if not a:approval_needed("APPROVAL_MISSING","Current plan requires local-session approval.")
    if a["status"]=="revoked":approval_needed("APPROVAL_REVOKED","Latest plan approval was revoked.")
    if a["status"]!="granted":approval_needed("APPROVAL_MISSING","Latest approval decision did not grant the plan.")
    if a["subject_digest"]!=sd or a["policy_digest"]!=policy_digest:approval_needed("APPROVAL_STALE","Approval no longer binds the current plan, scope, requirements or policy.")
    if not (instant(a["issued_at"])<=instant(now)<instant(a["expires_at"])) or instant(a["expires_at"])-instant(a["issued_at"])>timedelta(hours=max_hours):
        approval_needed("APPROVAL_STALE","Approval is expired, future-dated or invalid.")
    if a["actor"]!=ACTOR or a["subject_kind"]!="plan" or not a["authority_ref"].startswith("op-") or a["constraints"]!=["local-session-consent-only","plan-governance-only","no-application-or-process-execution"]:
        approval_needed("AUTHORITY_UNVERIFIED","Approval authority or constraints are not supported.")
    return a

def evaluate(p:Projection,t:dict,policy:dict,pd:str,args:dict,now:str,obs:list|None)->dict:
    shape_args("policy.record",args)
    op=args["operation"];paths=args["paths"];risk,reasons=assess(op,paths,highest(t["risk"],args["risk"]),args["network_required"])
    rules=[];codes=[];decision="deny";sd=None;ap=[]
    def deny(code,rule):codes.append(code);rules.append(rule)
    s=None
    if t["scope_ref"]:s=current_scope(p,t)
    # All hard denials collected; no allow overrides denies.
    if t["state"] in TERMINAL:deny("MODE_MUTATION_DENIED","terminal")
    if args["network_required"]:deny("NETWORK_DISABLED","framework.network")
    if args["classification"] not in ("PUBLIC","INTERNAL"):deny("DATA_CLASSIFICATION_DENIED","framework.classification")
    if op not in KNOWN_OPS:deny("MODE_MUTATION_DENIED","unknown-operation")
    if op in ("deploy","live_database","external_export"):deny("MODE_MUTATION_DENIED","framework.production")
    if risk in policy["blocked_risks"]:deny("MODE_MUTATION_DENIED","policy.blocked-risk")
    patterns=policy["denied_paths"]+(s["denied_paths"] if s else [])
    if any(denied_path(path,patterns) for path in paths):deny("POLICY_PATH_DENIED","deny-path-union")
    if s is not None:
        risk=highest(risk,s["risk"])
        if risk in policy["blocked_risks"]:deny("MODE_MUTATION_DENIED","scope.blocked-risk")
        if CLASSES[args["classification"]]>CLASSES[s["classification_limit"]]:deny("DATA_CLASSIFICATION_DENIED","scope.classification")
        if op not in s["allowed_operations"]:deny("MODE_MUTATION_DENIED","scope.operation")
    if paths and (s is None or not set(paths)<=set(s["allowed_paths"])):deny("POLICY_PATH_DENIED","scope.exact-paths")
    if op in ("read_workspace","mutate_application","native_verification") and (s is None or not freshness(p,t,obs)):deny("SCOPE_DRIFT","scope.freshness")
    if args.get("command_id") is not None or op=="native_verification":
        if not args.get("command_id") or args.get("command_id") not in policy["allowed_command_ids"]:deny("COMMAND_UNKNOWN","empty-command-catalog")
        deny("CAPABILITY_UNAVAILABLE","runner-unavailable")
    if op=="mutate_application" and t["mode"]!="IMPLEMENT":deny("MODE_MUTATION_DENIED","mode.implementation")
    if op=="write_aserf_state" and paths:deny("POLICY_PATH_DENIED","metadata-not-arbitrary-path")
    if not codes:
        if risk in policy["approval_required_risks"] or op=="mutate_application":
            ap=["plan"]
            if risk=="R3":
                deny("AUTHORITY_UNVERIFIED","higher-risk-authority-unavailable")
            else:
                try:
                    sd=subject(p,t,pd);live_approval(p,t,pd,now,policy["max_approval_hours"])
                except AserfError as exc:
                    decision="approval_required";codes.append(exc.code if exc.code.startswith("APPROVAL_") else "APPROVAL_MISSING");rules.append("approval.current")
                else:
                    if op=="mutate_application":deny("CAPABILITY_UNAVAILABLE","application-mutation-unavailable")
                    else:decision="allow"
        elif op in ("read_workspace","write_aserf_state"):decision="allow";rules.append("local-metadata-or-scoped-read")
    if decision=="allow" and codes:decision="deny"
    if not codes and decision=="deny":codes.append("CAPABILITY_UNAVAILABLE")
    return {"operation":op,"path_refs":paths,"command_id":args.get("command_id"),"risk":risk,"decision":decision,
            "reason_codes":sorted(set(codes)),"matched_rules":sorted(set(rules)),"policy_digest":pd,
            "approval_subject_digest":sd,"required_approval_types":ap}

@dataclass(frozen=True)
class Outcome:
    records:list[dict]
    data:dict
    primary_ref:str
    reasons:list[str]=field(default_factory=list)

def reduce(p:Projection, intent:dict, *, token:str, now:str, obs:list|None, policy:dict, pd:str, root_fingerprint:str, registry:Any)->Outcome:
    a=intent["action"];args=intent["args"];tid=intent["task_id"];pid=intent["project_id"]
    shape_args(a,args)
    rid=lambda kind:f"{kind}-{token}"
    if a=="task.create":
        if tid is not None or intent["expected_revision"] is not None:raise Invalid("New task requires null task identity and revision.")
        if args["mode"] not in registry.workflows()["templates"] or args["risk"] not in RANK:raise Invalid("Invalid mode or risk.")
        if args["risk"] in policy["blocked_risks"]:reject("Blocked risk cannot create governance task.")
        tid=str(uuid5(CREATE_NS,pid+":"+intent["request_id"]))
        if tid in p.tasks:raise Conflict("Deterministic task identity already exists.")
        t={**base("task",pid,tid,"task-"+tid,now),"title":args["title"],"intent":args["intent"],"mode":args["mode"],"risk":args["risk"],"state":"CREATED","scope_ref":None,"plan_ref":None,"updated_at":now}
        out=Outcome([t],{"task_id":tid,"revision":1,"state":"CREATED"},t["record_id"])
    else:
        t=p.task(tid)
        if t["project_id"]!=pid:reject("Task project mismatch.","POLICY_PROJECT_MISMATCH")
        if type(intent["expected_revision"]) is not int or intent["expected_revision"]!=t["revision"]:raise Conflict("Expected task revision conflicts.")
        if t["state"] in TERMINAL:reject("Terminal task cannot be modified.")
        planning=t["state"] in ("DISCOVERY","PLANNING")
        if a=="scope.set":
            if not planning:reject("Scope may be revised only in discovery or planning.")
            if args["instructions_reviewed"] is not True:raise Invalid("Explicit local instruction-review attestation required; no automatic resolver in Phase 2.")
            paths=sorted(args["allowed_paths"]);unique(paths,"scope path")
            ops=sorted(args["allowed_operations"]);unique(ops,"scope operation")
            if not set(ops)<={"read_workspace","write_aserf_state","mutate_application","native_verification"}:reject("Forbidden or unknown scope operation.")
            if "mutate_application" in ops and t["mode"]!="IMPLEMENT":reject("Mode cannot scope application mutation.")
            if "native_verification" in ops and t["mode"] not in ("IMPLEMENT","VERIFY_ONLY"):reject("Mode cannot scope native verification.")
            if args["classification_limit"] not in ("PUBLIC","INTERNAL"):reject("Phase 2 scope cannot include confidential/restricted data.","DATA_CLASSIFICATION_DENIED")
            for pattern in args["denied_paths"]:validate_pattern(pattern)
            denied=sorted(set(policy["denied_paths"]+list(DEFAULT_DENIES)+args["denied_paths"]))
            if any(denied_path(x,denied) for x in paths):reject("Scope includes a denied path.","POLICY_PATH_DENIED")
            if obs is None or [x["path"] for x in obs]!=paths:raise Invalid("Scope requires exact bounded observation.")
            risk=highest(t["risk"],*(assess(op,paths)[0] for op in ops))
            if risk in policy["blocked_risks"]:reject("Scope risk is blocked.")
            sn={**base("snapshot",pid,tid,rid("snapshot"),now,actor=SYSTEM),"root_fingerprint":root_fingerprint,
                "head_commit":None,"branch":None,"manifest":obs,"omitted":[],"completeness":"bounded","observed_at":now}
            sn["digest"]=subject_digest(sn,"digest")
            prev=p.latest(tid,"scope");s={**base("scope",pid,tid,prev["record_id"] if prev else rid("scope"),now,prev),
               "baseline_snapshot_ref":sn["record_id"],"allowed_paths":paths,"denied_paths":denied,"allowed_operations":ops,
               "excluded_systems":sorted(set(args.get("excluded_systems",[])+["production","live-database","external-network","no-automatic-git-inventory","manual-local-instruction-attestation"])),
               "classification_limit":args["classification_limit"],"risk":risk,"required_gates":["G02","G03","G04","G05"] if t["mode"]=="IMPLEMENT" else ["G02","G03"]}
            s["digest"]=subject_digest(s,"digest")
            out=Outcome([sn,s,update_task(t,now,scope_ref=s["record_id"],plan_ref=None,risk=risk)],{"scope_ref":s["record_id"],"snapshot_ref":sn["record_id"],"scope_digest":s["digest"],"risk":risk},s["record_id"])
        elif a=="requirement.upsert":
            if not planning:reject("Requirements may be revised only during discovery/planning.")
            prev=p.ref(args["requirement_ref"],tid,"requirement") if "requirement_ref" in args else None
            cs=args["acceptance_criteria"];unique([c["criterion_id"] for c in cs],"criterion identity")
            other={c["criterion_id"] for r in requirements(p,t) if not prev or r["record_id"]!=prev["record_id"] for c in r["acceptance_criteria"]}
            if set(c["criterion_id"] for c in cs)&other:raise Invalid("Criterion identity already exists in this task.")
            src=args.get("source_refs",[]);unique(src,"source reference")
            for ref in src:p.ref(ref,tid)
            r={**base("requirement",pid,tid,prev["record_id"] if prev else rid("req"),now,prev),
               "kind":args["kind"],"statement":args["statement"],"priority":args["priority"],"status":"proposed","source_refs":src,"acceptance_criteria":cs}
            out=Outcome([r,update_task(t,now,plan_ref=None)],{"requirement_ref":r["record_id"],"revision":r["revision"]},r["record_id"])
        elif a=="plan.draft":
            if t["state"]!="PLANNING":reject("Plan drafting requires PLANNING state.")
            assert_fresh(p,t,obs);s=current_scope(p,t);snap=snapshot_for(p,t);prev=p.latest(tid,"plan")
            plan={**base("plan",pid,tid,prev["record_id"] if prev else rid("plan"),now,prev),
                  "scope_ref":s["record_id"],"scope_digest":s["digest"],"baseline_snapshot_ref":snap["record_id"],
                  "policy_digest":pd,"risk":t["risk"],"status":"proposed","steps":args["steps"],"verification_ids":args["verification_ids"],"rollback":args["rollback"]}
            plan["digest"]=subject_digest(plan,"digest");plan_validate(p,t,plan,pd)
            out=Outcome([plan,update_task(t,now,plan_ref=plan["record_id"])],{"plan_ref":plan["record_id"],"revision":plan["revision"],"digest":plan["digest"]},plan["record_id"])
        elif a=="decision.record":
            if not planning:reject("Decision proposals are restricted to discovery/planning.")
            unique(args["alternatives"],"decision alternative")
            if args["selected_option"] not in args["alternatives"]:raise Invalid("Selected decision must be an alternative.")
            src=args.get("source_refs",[]);unique(src,"source reference")
            for ref in src:p.ref(ref,tid)
            if args.get("supersedes"):p.ref(args["supersedes"],tid,"decision")
            d={**base("decision",pid,tid,rid("decision"),now),"question":args["question"],"alternatives":args["alternatives"],
               "rationale":args["rationale"],"selected_option":args["selected_option"],"status":"proposed","source_refs":src,
               "supersedes":args.get("supersedes"),"approval_ref":None}
            out=Outcome([d,update_task(t,now,plan_ref=None)],{"decision_ref":d["record_id"],"revision":1},d["record_id"])
        elif a in ("approval.grant","approval.deny"):
            if t["state"]!="AWAITING_APPROVAL" or t["mode"]!="IMPLEMENT":reject("Plan approval requires IMPLEMENT/AWAITING_APPROVAL.")
            if t["risk"] in ("R3","R4"):approval_needed("AUTHORITY_UNVERIFIED","Higher-risk approval needs an unimplemented authority channel.")
            assert_fresh(p,t,obs);sd=subject(p,t,pd);prior=p.latest(tid,"approval")
            hours=args["expires_in_hours"]
            if hours>policy["max_approval_hours"]:raise Invalid("Approval duration exceeds policy.")
            app={**base("approval",pid,tid,rid("approval"),now),"subject_kind":"plan","subject_digest":sd,"policy_digest":pd,
                 "status":"granted" if a=="approval.grant" else "denied","authority_ref":rid("op"),"issued_at":now,
                 "expires_at":utc(instant(now)+timedelta(hours=hours)),
                 "constraints":["local-session-consent-only","plan-governance-only","no-application-or-process-execution"],
                 "supersedes":prior["record_id"] if prior else None}
            out=Outcome([app,update_task(t,now)],{"approval_ref":app["record_id"],"subject_digest":sd,"revision":1},app["record_id"])
        elif a=="approval.revoke":
            app=p.ref(args["approval_ref"],tid,"approval");latest=p.latest(tid,"approval")
            if app!=latest or app["status"]!="granted":reject("Only the latest granted approval may be revoked.")
            revoked={**app,"revision":app["revision"]+1,"status":"revoked","actor":ACTOR.copy(),"authority_ref":rid("op")}
            out=Outcome([revoked,update_task(t,now)],{"revocation_ref":revoked["record_id"],"event_ref":rid("ev")},revoked["record_id"],["APPROVAL_REVOKED"])
        elif a in ("task.transition","task.pause","task.cancel"):
            target=args["target_state"] if a=="task.transition" else "PAUSED" if a=="task.pause" else "CANCELLED"
            if a=="task.transition" and target in ("PAUSED","CANCELLED"):reject("Use the explicit pause or cancellation operation.")
            edge=next((e for e in registry.workflows()["templates"][t["mode"]] if e["from"]==t["state"] and e["to"]==target),None)
            if edge is None:raise Invalid("Transition not in the mode-specific workflow.","INVALID_TRANSITION")
            for g in edge["guards"]:
                if g=="G01":pass
                elif g=="G02":assert_fresh(p,t,obs)
                elif g=="G03":assert_fresh(p,t,obs);subject(p,t,pd)
                elif g in ("G04","G05"):assert_fresh(p,t,obs);live_approval(p,t,pd,now,policy["max_approval_hours"])
                elif g=="G10":
                    if a!="task.pause" or args["incomplete"] is not True:raise Invalid("Phase 2 pause requires explicit incomplete capture.")
                elif g=="G12":
                    if a!="task.cancel":reject("Cancellation requires explicit local operation.")
                else:raise Unavailable("Transition requires later-phase gate "+g+"; no evidence or capability is fabricated.")
            updated=update_task(t,now,state=target)
            data={"task_ref":t["record_id"],"revision":updated["revision"],"event_ref":rid("ev"),"gate_refs":edge["guards"]}
            if a=="task.pause":data={"task_ref":t["record_id"],"revision":updated["revision"],"checkpoint_ref":None}
            if a=="task.cancel":data={"task_ref":t["record_id"],"revision":updated["revision"],"event_ref":rid("ev")}
            out=Outcome([updated],data,t["record_id"])
        elif a=="policy.record":
            ev=evaluate(p,t,policy,pd,args,now,obs)
            rec={**base("policy-decision",pid,tid,rid("policy"),now,actor=SYSTEM),**ev}
            out=Outcome([rec,update_task(t,now)],{"decision_ref":rec["record_id"],"decision":rec["decision"],"reason_codes":rec["reason_codes"],"policy_digest":pd},rec["record_id"],rec["reason_codes"])
        else:raise Invalid("Unknown governance action.")
    for rec in out.records:registry.validate(rec["schema"].split(".")[1].split("/")[0],rec)
    return out
