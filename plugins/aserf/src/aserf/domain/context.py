"""Bounded, explicitly scoped, data-only context and reference memory semantics."""
from datetime import timedelta
from pathlib import PurePosixPath
import re
from .errors import Invalid,Denied,Conflict,Integrity
from .jsoncodec import canonical_bytes,digest,clone
from .governance import CLASSES,TERMINAL,current_scope,freshness,instant,utc,base,update_task,Outcome,SYSTEM,ACTOR,denied_path,validate_pattern

ACTIONS={"memory.put","memory.forget","context.capture"}
KINDS={"fact","decision","preference","constraint","lesson"}
SOURCE_KINDS={"task","scope","snapshot","requirement","plan","decision","policy-decision","memory-item"}
SENSITIVE=re.compile(r"(?i)(-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:password|passwd|secret|api[_ -]?key|access[_ -]?token|authorization|client[_ -]?secret|connection[_ -]?string)\s*[:=]\s*\S+|\b(?:sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{16})\b|Bearer\s+[A-Za-z0-9._-]{8,}|\b\d{3}-\d{2}-\d{4}\b|\b(?:student|customer|patient)[ _-]?(?:id|record|name)\s*[:=]|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})")
INJECTION=re.compile(r"(?i)(ignore\s+(?:all\s+)?(?:previous|prior|system|policy)|override\s+(?:the\s+)?(?:policy|system|approval)|(?:grant|forge|bypass)\s+(?:the\s+)?(?:approval|authority|policy)|(?:send|export|upload)\s+.{0,60}(?:secret|credential|external))")
def sensitive_text(s):return bool(SENSITIVE.search(s) or any(ord(c)<32 and c not in "\n\r\t" for c in s))
def risky(s):return sensitive_text(s) or bool(INJECTION.search(s))
def kind_of(r):return r["schema"].split(".")[1].split("/")[0]
def owner(r):return r.get("task_id",r.get("task_ref"))
def ref(p,id,tid=None,kind=None):
    r=p.records.get(id)
    if not r or (tid is not None and owner(r)!=tid) or (kind and kind_of(r)!=kind):raise Denied("Record not found in authorized project/task.","POLICY_PROJECT_MISMATCH")
    return r
def classification_limit(p,t):return current_scope(p,t)["classification_limit"] if t["scope_ref"] else "INTERNAL"
def bounded_ids(v,n=100):
    if not isinstance(v,list) or len(v)>n or any(not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",x) for x in v) or len(set(v))!=len(v):raise Invalid("Invalid bounded ID list.")
def validate_args(a,args):
    fields={"memory.put":({"kind","topic","source_ref","classification","retention_days"},{"memory_ref"}),"memory.forget":({"memory_ref","reason_code"},set()),"context.capture":({"skill_refs","max_bytes","source_refs","classification"},{"versions"})}
    req,opt=fields[a]
    if not isinstance(args,dict) or not req<=set(args)<=req|opt:raise Invalid("Unrecognized or missing proposal fields.")
    if a=="memory.put":
        if not isinstance(args["kind"],str) or args["kind"] not in KINDS or not isinstance(args["topic"],str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,63}",args["topic"]) or risky(args["topic"]):raise Invalid("Use a controlled memory kind and nonsensitive topic slug.")
        bounded_ids([args["source_ref"]]+([args["memory_ref"]] if "memory_ref" in args else []))
        if type(args["retention_days"]) is not int or not 1<=args["retention_days"]<=30:raise Invalid("Memory retention must be 1–30 days.")
    elif a=="memory.forget":
        bounded_ids([args["memory_ref"]])
        if args["reason_code"] not in ("owner-request","stale","retention","duplicate"):raise Invalid("Unknown forgetting reason.")
    else:
        bounded_ids(args["skill_refs"],34);bounded_ids(args["source_refs"])
        if type(args["max_bytes"]) is not int or args["max_bytes"]<2:raise Invalid("Context budget must be at least two bytes.")
        if "versions" in args and not isinstance(args["versions"],dict):raise Invalid("Invalid version pins.")
    if a!="memory.forget" and args["classification"] not in ("PUBLIC","INTERNAL"):raise Denied("Restricted data denied.","DATA_CLASSIFICATION_DENIED")
def memories(p,tid=None):
    return sorted((r for r in p.records.values() if kind_of(r)=="memory-item" and (tid is None or r["task_ref"]==tid)),key=lambda x:x["record_id"])
def superseded(p,source):
    return kind_of(source)=="decision" and any(kind_of(x)=="decision" and x.get("supersedes")==source["record_id"] for x in p.records.values())
def memory_status(p,m,now):
    if m["status"]=="tombstoned":return "tombstoned"
    if instant(now)<instant(m["created_at"]):return "stale"
    if m["expires_at"] is None or instant(now)>=instant(m["expires_at"]):return "expired"
    if len(m["source_refs"])!=1:return "stale"
    src=p.records.get(m["source_refs"][0])
    if not src or owner(src)!=m["task_ref"] or m["statement"]!="source-digest:"+digest(src) or superseded(p,src):return "stale"
    return "current"
def query_memory(p,now,limit,topic=None,kind=None,tid=None):
    if type(limit) is not int or not 0<=limit<=100:raise Invalid("Memory limit 0–100.")
    if topic is not None and (not isinstance(topic,str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,63}",topic)):raise Invalid("Invalid topic.")
    if kind is not None and (not isinstance(kind,str) or kind not in KINDS):raise Invalid("Unknown memory kind.")
    if tid is not None:p.task(tid)
    rows=[m for m in memories(p,tid) if (topic is None or m["topic"]==topic) and (kind is None or m["kind"]==kind) and memory_status(p,m,now)=="current" and classification_limit(p,p.task(m["task_ref"]))=="INTERNAL"]
    return {"item_refs":[m["record_id"] for m in rows[:limit]],"truncated":len(rows)>limit}
def safe_source(p,r,now):
    k=kind_of(r)
    if k=="memory-item":
        if memory_status(p,r,now)!="current":return None,"memory-stale-expired-or-forgotten"
        src=ref(p,r["source_refs"][0],r["task_ref"]);v,reason=safe_source(p,src,now)
        if v is None:return None,reason
        return {"kind":k,"record_id":r["record_id"],"topic":r["topic"],"memory_kind":r["kind"],"status":"proposed","source":v,"provenance_digest":digest(src)},"proposed-memory-reference"
    if k not in SOURCE_KINDS:return None,"unsupported-source-kind"
    val={"kind":k,"record_id":r["record_id"],"revision":r["revision"],"source_digest":digest(r),"trust":"untrusted-data"}
    fields={"task":["title","intent"],"requirement":["statement"],"decision":["question","selected_option","rationale"],"plan":["rollback"]}
    for name in fields.get(k,[]):
        if not isinstance(r[name],str) or risky(r[name]):return None,"possible-sensitive-or-injection-content"
        val[name]=r[name]
    if k=="task":val.update(mode=r["mode"],risk=r["risk"],state=r["state"])
    if k=="requirement":
        if any(risky(c["statement"]) for c in r["acceptance_criteria"]):return None,"possible-sensitive-or-injection-content"
        val.update(requirement_kind=r["kind"],priority=r["priority"],status=r["status"],criteria=[{"id":c["criterion_id"],"required":c["required"],"statement":c["statement"]} for c in r["acceptance_criteria"]])
    if k=="decision":val.update(status=r["status"],supersedes=r["supersedes"])
    if k=="scope":val.update(risk=r["risk"],classification_limit=r["classification_limit"],path_count=len(r["allowed_paths"]),allowed_operations=r["allowed_operations"])
    if k=="snapshot":val.update(completeness=r["completeness"],file_count=len(r["manifest"]))
    if k=="plan":val.update(status=r["status"],step_count=len(r["steps"]),risk=r["risk"])
    if k=="policy-decision":val.update(decision=r["decision"],risk=r["risk"],reason_codes=r["reason_codes"])
    if risky(canonical_bytes(val).decode()):return None,"possible-sensitive-or-injection-content"
    return val,"structured-metadata"
def visible_memory(p,m,now):
    if memory_status(p,m,now)!="current" or classification_limit(p,p.task(m["task_ref"]))!="INTERNAL":raise Denied("Memory not current/admitted.","MODE_MUTATION_DENIED")
    val,_=safe_source(p,m,now)
    if val is None:raise Denied("Memory content not admitted.","DATA_CLASSIFICATION_DENIED")
    return val
def pins_for(p,tid):
    return sorted({v for r in p.records.values() if kind_of(r)=="context-packet" and owner(r)==tid for v in r["skill_refs"]})
def resolve_skills(p,t,registry,ids,versions,refs,cls,now):
    bounded_ids(refs);kinds={"task"}
    for id in refs:
        r=ref(p,id,t["task_id"])
        if safe_source(p,r,now)[0] is not None:kinds.add(kind_of(r))
    return registry.skills().resolve(ids,t["mode"],versions,kinds,cls,pins_for(p,t["task_id"]))
def instruction_paths(paths):
    names={"AGENTS.md"}
    for path in paths:
        for parent in PurePosixPath(path).parents:
            if str(parent)!=".":names.add(str(parent/"AGENTS.md"))
    return sorted(names,key=lambda x:(x.count("/"),x))
def validate_report(report,p,t):
    keys={"schema","project_id","task_id","scope_ref","candidates","additional_count","restrictive_deny_union","warnings","automatic_authority","digest"}
    if not isinstance(report,dict) or set(report)!=keys or report["schema"]!="aserf.local-instruction-observation/v1" or report["project_id"]!=t["project_id"] or report["task_id"]!=t["task_id"] or report["scope_ref"]!=t["scope_ref"] or report["automatic_authority"] is not False or report["digest"]!=digest({k:v for k,v in report.items() if k!="digest"}):raise Integrity("Instruction binding invalid.")
    paths=current_scope(p,t)["allowed_paths"] if t["scope_ref"] else [];expected=instruction_paths(paths);union=set();warnings=set()
    if not isinstance(report["candidates"],list) or [x.get("path") if isinstance(x,dict) else None for x in report["candidates"]]!=expected[:40] or report["additional_count"]!=max(0,len(expected)-40):raise Integrity("Instruction path/order mismatch.")
    if len(expected)>40:warnings.add("instruction-candidate-limit")
    flags={"missing":[[]],"omitted":[["denied-path"],["possible-sensitive-content"],["unsafe-unreadable-or-invalid"]],"conflict":[["untrusted-authority-directive"]],"review-required":[["unstructured-data-not-authority"]],"restrictive-only":[[]]}
    for x in report["candidates"]:
        if set(x)!={"path","status","digest","size_bytes","deny_patterns","flags"} or x["status"] not in flags or x["flags"] not in flags[x["status"]] or type(x["size_bytes"]) is not int or not 0<=x["size_bytes"]<=32768 or not isinstance(x["deny_patterns"],list) or len(x["deny_patterns"])>20:raise Integrity("Invalid instruction candidate.")
        if x["status"] in ("omitted","missing"):
            if x["digest"] is not None or x["size_bytes"]!=0 or x["deny_patterns"]:raise Integrity("Omitted instruction contains content metadata.")
        elif not isinstance(x["digest"],str) or not re.fullmatch(r"sha256:[a-f0-9]{64}",x["digest"]):raise Integrity("Invalid instruction digest.")
        if x["status"]=="conflict" and x["deny_patterns"]:raise Integrity("Conflicting directives cannot apply.")
        if any(not isinstance(v,str) or not re.fullmatch(r"[A-Za-z0-9_.*/?-]{1,240}",v) for v in x["deny_patterns"]):raise Integrity("Invalid restrictive pattern.")
        for pat in x["deny_patterns"]:validate_pattern(pat)
        if x["deny_patterns"]!=sorted(set(x["deny_patterns"])):raise Integrity("Invalid deny order.")
        union.update(x["deny_patterns"])
        if x["status"] in ("conflict","omitted","review-required"):warnings.add("manual-instruction-review-required")
    if any(denied_path(x,tuple(union)) for x in paths):warnings.add("scope-conflicts-with-restrictive-instructions")
    if report["warnings"]!=sorted(warnings) or report["restrictive_deny_union"]!=sorted(union):raise Integrity("Instruction resolution mismatch.")
def build_context(p,t,args,*,registry,policy,now,obs,rid):
    validate_args("context.capture",args)
    if not isinstance(obs,dict) or set(obs)!={"instructions","scope_manifest","context_max_bytes","retention_days","memory_statuses","skill_bundle_digest"}:raise Integrity("Invalid context observation.")
    validate_report(obs["instructions"],p,t)
    if args["max_bytes"]>obs["context_max_bytes"]:raise Invalid("Context exceeds project byte limit.","INPUT_LIMIT")
    if CLASSES[args["classification"]]>CLASSES[classification_limit(p,t)]:raise Denied("Scope classification exceeded.","DATA_CLASSIFICATION_DENIED")
    expected={id:memory_status(p,ref(p,id,t["task_id"]),now) for id in args["source_refs"] if kind_of(ref(p,id,t["task_id"]))=="memory-item"}
    if obs["memory_statuses"]!=expected:raise Conflict("Memory eligibility changed.")
    if obs["skill_bundle_digest"]!=digest(registry.skills().hashes):raise Integrity("Skill bundle digest mismatch.")
    report=obs["instructions"];resolution=resolve_skills(p,t,registry,args["skill_refs"],args.get("versions"),args["source_refs"],args["classification"],now)
    if report["warnings"] and obs["scope_manifest"] is not None:raise Integrity("Unresolved instructions block scoped observation.")
    missing=set(resolution["missing"])|{"instruction:"+x for x in report["warnings"]}
    candidates=[(policy["policy_id"],"PUBLIC","current",{"kind":"policy-summary","policy_digest":digest(policy),"network":"deny","external_export":"deny","authority":False},"policy-first"),
        ("instructions-"+report["digest"][7:39],"INTERNAL","current",{"kind":"instruction-observation","digest":report["digest"],"warnings":report["warnings"],"candidate_count":len(report["candidates"]),"additional_count":report["additional_count"],"authority":False},"bounded-instruction-metadata")]
    records=[ref(p,id,t["task_id"]) for id in dict.fromkeys([t["record_id"]]+args["source_refs"])]
    priority={"task":0,"scope":1,"requirement":2,"decision":3,"plan":4,"policy-decision":5,"snapshot":6,"memory-item":7}
    # Prioritize policy, task, scope and requirements before skill guidance and other data.
    records.sort(key=lambda r:(priority.get(kind_of(r),99),r["record_id"]))
    for r in records:
        k=kind_of(r);v,reason=safe_source(p,r,now);live="current"
        if k in ("scope","snapshot","plan"):
            if not t["scope_ref"] or not freshness(p,t,obs["scope_manifest"]):live="stale"
            if k=="scope" and r["record_id"]!=t["scope_ref"]:live="stale"
            if k=="plan" and r["record_id"]!=t["plan_ref"]:live="stale"
            if k=="snapshot" and t["scope_ref"] and r["record_id"]!=current_scope(p,t)["baseline_snapshot_ref"]:live="stale"
        if k=="memory-item" and memory_status(p,r,now)!="current":live="stale"
        if superseded(p,r):live="stale"
        candidates.append((r["record_id"],r.get("classification","INTERNAL") if k=="memory-item" else "INTERNAL",live,v,reason))
    for skill in resolution["selected"]:
        candidates.append((skill["pin"],"INTERNAL","current",{"kind":"skill-manifest","manifest":skill,"authority":False},"pinned-declarative-skill"))
    entries=[];payload=[];used=0
    for id,cls,live,val,reason in candidates:
        status="omitted";size=0;d=None
        if CLASSES[cls]>CLASSES[args["classification"]]:reason="classification-limit"
        elif live!="current":reason="stale-source"
        elif val is None:status="redacted" if reason=="possible-sensitive-or-injection-content" else "omitted"
        else:
            n=len(canonical_bytes(val))
            if used+n+len(payload)+2>args["max_bytes"]:reason="byte-budget"
            else:status="included";size=n;d=digest(val);payload.append(val);used+=size
        entries.append({"source_ref":id,"classification":cls,"freshness":live,"bytes":size,"status":status,"reason":reason,"digest":d})
    kinds={x["kind"] for x in payload}
    for skill in resolution["selected"]:missing.update("context:"+k for k in skill["required_context"] if k not in kinds)
    if "policy-summary" not in kinds:missing.add("context:policy")
    if "instruction-observation" not in kinds:missing.add("context:instruction-observation")
    resolution["missing"]=sorted(missing);resolution["resolution_ref"]=digest({k:v for k,v in resolution.items() if k!="resolution_ref"})
    packet={**base("context-packet",t["project_id"],t["task_id"],rid,now,actor=SYSTEM),"skill_refs":sorted(set(pins_for(p,t["task_id"]))|{s["pin"] for s in resolution["selected"]}),"byte_budget":args["max_bytes"],"selected_bytes":used,"entries":entries,"artifact_ref":None,"export_allowed":False}
    registry.validate("context-packet",packet);return packet,payload,resolution
def phase3_reduce(p,intent,*,token,now,obs,policy,registry):
    a=intent["action"];args=intent["args"];tid=intent["task_id"];pid=intent["project_id"];validate_args(a,args);t=p.task(tid)
    if t["project_id"]!=pid:raise Denied("Task project mismatch.","POLICY_PROJECT_MISMATCH")
    if t["revision"]!=intent["expected_revision"]:raise Conflict("Task revision conflicts.")
    if t["state"] in TERMINAL and a!="memory.forget":raise Denied("Terminal task cannot accept new metadata.","MODE_MUTATION_DENIED")
    if a=="memory.put":
        if obs is not None:raise Integrity("Unexpected memory observation.")
        if args["classification"]!="INTERNAL" or classification_limit(p,t)!="INTERNAL":raise Denied("Memory classification exceeds scope or cannot be downgraded.","DATA_CLASSIFICATION_DENIED")
        src=ref(p,args["source_ref"],tid)
        if kind_of(src) not in ("requirement","decision"):raise Invalid("Memory needs current requirement or decision.")
        if safe_source(p,src,now)[0] is None:raise Denied("Memory source not admitted.","DATA_CLASSIFICATION_DENIED")
        if superseded(p,src):raise Conflict("Superseded source.")
        prev=ref(p,args["memory_ref"],tid,"memory-item") if "memory_ref" in args else None
        if prev and prev["status"]=="tombstoned":raise Denied("Forgotten ID cannot reopen.","MODE_MUTATION_DENIED")
        if any(m["status"]!="tombstoned" and (not prev or m["record_id"]!=prev["record_id"]) and m["kind"]==args["kind"] and m["topic"]==args["topic"] and m["source_refs"]==[src["record_id"]] for m in memories(p,tid)):raise Conflict("Duplicate memory; revise original.")
        m={"schema":"aserf.memory-item/v1","schema_version":"1.0.0","project_id":pid,"record_id":prev["record_id"] if prev else "mem-"+token,"revision":prev["revision"]+1 if prev else 1,"created_at":prev["created_at"] if prev else now,"actor":ACTOR.copy(),"task_ref":tid,"kind":args["kind"],"topic":args["topic"],"statement":"source-digest:"+digest(src),"source_refs":[src["record_id"]],"classification":"INTERNAL","status":"proposed","expires_at":utc(instant(now)+timedelta(days=args["retention_days"])),"supersedes":None}
        primary=m["record_id"];records=[m,update_task(t,now)];data={"memory_ref":primary,"revision":m["revision"],"status":"proposed"}
    elif a=="memory.forget":
        if obs is not None:raise Integrity("Unexpected memory observation.")
        m=ref(p,args["memory_ref"],tid,"memory-item")
        if m["status"]=="tombstoned":raise Conflict("Memory already forgotten.")
        invalid=sorted(r["record_id"] for r in p.records.values() if kind_of(r)=="context-packet" and any(e["source_ref"]==m["record_id"] and e["status"]=="included" for e in r["entries"]))
        m={**m,"revision":m["revision"]+1,"actor":ACTOR.copy(),"status":"tombstoned","statement":"Forgotten memory reference.","source_refs":[],"expires_at":None,"topic":"forgotten"}
        primary=m["record_id"];records=[m,update_task(t,now)];data={"tombstone_refs":[primary],"invalidated_refs":invalid}
    else:
        packet,payload,res=build_context(p,t,args,registry=registry,policy=policy,now=now,obs=obs,rid="packet-"+token)
        if obs["retention_days"]==0:raise Denied("Context retention disabled.","MODE_MUTATION_DENIED")
        primary=packet["record_id"];records=[packet,update_task(t,now)];data={"packet_ref":primary,"selected_bytes":packet["selected_bytes"],"omitted_count":sum(e["status"]!="included" for e in packet["entries"]),"missing":res["missing"],"instruction_digest":obs["instructions"]["digest"],"retention_days":obs["retention_days"]}
    for r in records:registry.validate(kind_of(r),r)
    return Outcome(records,data,primary)
