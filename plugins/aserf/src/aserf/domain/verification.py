"""Phase 4 deterministic bounded observation and synthetic verification records."""
from __future__ import annotations
import re
from .errors import Invalid,Denied,Conflict,Integrity,Unavailable
from .jsoncodec import digest,subject_digest,clone
from .governance import (base,update_task,Outcome,SYSTEM,TERMINAL,current_scope,
    denied_path,assert_fresh,live_approval,assess,highest,instant)
from .context import risky,bounded_ids

from .synthetic_application import COMMAND as APP_COMMAND, PATH as APP_PATH, DIGESTS as APP_DIGESTS, LIMITATIONS as APP_LIMITATIONS

COMMAND="synthetic.equal"
VERSION="1.0.0"
ACTIONS={"repo.capture","repo.diff","verification.prepare","verification.abandon"}
INTERNAL="verification.finish"
ARGV=["/usr/bin/unshare","[fixed-isolation-options]","/usr/bin/python3","[fixed-synthetic-worker]","[typed-integers]"]
LIMITATIONS=["bounded-local-observation","out-of-scope-file-bytes-not-read","git-index-v2-sha1-only","ignore-semantics-local-literal-subset","not-application-verification"]
REASONS={"SYNTHETIC_CHECK_PASS","SYNTHETIC_CHECK_FAIL","ISOLATION_UNAVAILABLE","EXECUTABLE_MISSING","COMMAND_TIMEOUT","COMMAND_INTERRUPTED","OUTPUT_LIMIT","INVALID_RECEIPT","SCOPE_DRIFT","INVOCATION_UNCERTAIN"}
def command_manifest(registry,command=COMMAND):
    c={"schema":"aserf.command/v1","schema_version":"1.0.0","id":COMMAND,"version":VERSION,
       "executable":"/usr/bin/unshare","argv_template":ARGV[1:],
       "args_schema":{"type":"object","properties":{"left":{"type":"integer","minimum":0,"maximum":1000},"right":{"type":"integer","minimum":0,"maximum":1000}},"required":["left","right"],"additionalProperties":False},
       "cwd":"project-root","default_timeout_seconds":5,"max_timeout_seconds":5,"network_required":False,"writes":[],
       "classification":"verification","result_parser":"synthetic-equality-v1","requires":["linux-user-net-mount-pid-empty-chroot"],"allowed_modes":["IMPLEMENT"]}
    if command==APP_COMMAND:
        c.update(id=APP_COMMAND,args_schema={"type":"object","properties":{},"required":[],"additionalProperties":False},
                 argv_template=["[fixed-isolation-options]","/usr/bin/python3","[fixed-application-worker]","[observed-variant]"],
                 result_parser="closed-application-native-v1")
    elif command!=COMMAND:raise Denied("Unknown fixed command.","COMMAND_UNKNOWN")
    registry.validate("command",c);return c
def validate_command(args):
    if not isinstance(args,dict) or set(args)!={"left","right"} or any(type(v) is not int or not 0<=v<=1000 for v in args.values()):
        raise Invalid("Only two synthetic integers from 0 to 1000 are admitted.")
def validate_args(action,args):
    keys={"repo.capture":set(),"repo.diff":{"baseline_ref"},"verification.prepare":{"command_id","args","timeout_seconds","baseline_ref"},"verification.abandon":{"invocation_ref"},INTERNAL:{"invocation_ref"}}
    if not isinstance(args,dict) or set(args)!=keys[action]:raise Invalid("Closed Phase 4 proposal fields required.")
    if "baseline_ref" in args:bounded_ids([args["baseline_ref"]])
    if "invocation_ref" in args:bounded_ids([args["invocation_ref"]])
    if action=="verification.prepare":
        if args["command_id"] not in (COMMAND,APP_COMMAND):raise Denied("Unknown fixed synthetic command.","COMMAND_UNKNOWN")
        if args["command_id"]==APP_COMMAND:
            if args["args"]!={}:raise Invalid("Application fixture admits only empty arguments.")
        else:validate_command(args["args"])
        if type(args["timeout_seconds"]) is not int or not 1<=args["timeout_seconds"]<=5:raise Invalid("Synthetic timeout is 1–5 seconds.")
def pending(p,tid=None):
    return [r for r in p.records.values() if r["schema"]=="aserf.invocation/v1" and r["status"] in ("pending","started") and (tid is None or r["task_id"]==tid)]
def dg(x):return isinstance(x,str) and re.fullmatch(r"sha256:[a-f0-9]{64}",x) is not None
def validate_repository(obs,p,t,root):
    s=current_scope(p,t)
    keys={"schema","project_id","task_id","scope_digest","root_fingerprint","head_commit","branch_digest","index_digest","index_entries","directory","ignore_digest","ignore_status","instruction_digest","manifest","omitted","completeness"}
    if not isinstance(obs,dict) or set(obs)!=keys or obs["schema"]!="aserf.local-repository-observation/v1" or obs["project_id"]!=t["project_id"] or obs["task_id"]!=t["task_id"] or obs["scope_digest"]!=s["digest"] or obs["root_fingerprint"]!=root or obs["completeness"]!="bounded":
        raise Integrity("Repository observation binding invalid.")
    if "read_workspace" not in s["allowed_operations"] or s["classification_limit"]!="INTERNAL":raise Denied("Repository observation requires INTERNAL read scope.")
    if obs["head_commit"] is not None and (not isinstance(obs["head_commit"],str) or not re.fullmatch(r"[a-f0-9]{40}",obs["head_commit"])):raise Integrity("Git HEAD invalid.")
    if obs["branch_digest"] is not None and not dg(obs["branch_digest"]):raise Integrity("Git branch digest invalid.")
    if any(not dg(obs[k]) for k in ("index_digest","ignore_digest","instruction_digest")) or type(obs["index_entries"]) is not int or not 0<=obs["index_entries"]<=10000 or obs["ignore_status"] not in ("local-subset-unknown","local-literal-subset"):raise Integrity("Repository metadata invalid.")
    d=obs["directory"]
    if not isinstance(d,dict) or set(d)!={"name_digest","entries","omitted","warnings"} or not dg(d["name_digest"]) or any(type(d[k]) is not int or not 0<=d[k]<=2000 for k in ("entries","omitted")) or d["entries"]+d["omitted"]>2000 or not isinstance(d["warnings"],list) or d["warnings"]!=sorted(set(d["warnings"])) or not set(d["warnings"])<={"UNSAFE_PATH_OMITTED","LINK_OMITTED","SPECIAL_FILE_OMITTED"}:raise Integrity("Directory inventory metadata invalid.")
    paths=[];total=0
    if not isinstance(obs["manifest"],list) or not isinstance(obs["omitted"],list) or len(obs["manifest"])+len(obs["omitted"])>100:raise Integrity("Repository rows invalid.")
    for row in obs["manifest"]:
        if not isinstance(row,dict) or set(row)!={"path","kind","digest","size_bytes"} or row["kind"] not in ("tracked","untracked","ignored"):raise Integrity("Repository row shape invalid.")
        if row["kind"]=="ignored":
            if row["digest"] is not None or row["size_bytes"] is not None:raise Integrity("Ignored content must not be included.")
        else:
            if not dg(row["digest"]) or type(row["size_bytes"]) is not int or not 0<=row["size_bytes"]<=1048576:raise Integrity("Repository file bounds invalid.")
            total+=row["size_bytes"]
        paths.append(row["path"])
    for row in obs["omitted"]:
        if not isinstance(row,dict) or set(row)!={"path","reason"} or row["reason"] not in {"UNSUPPORTED_GIT_ENTRY","IGNORE_STATUS_UNKNOWN","PATH_MISSING_OR_UNREADABLE","UNSAFE_PATH_OMITTED","PATH_MISSING","UNSAFE_OR_OVERSIZED","POSSIBLE_SENSITIVE_OR_BINARY"}:raise Integrity("Repository omission invalid.")
        paths.append(row["path"])
    if sorted(paths)!=sorted(s["allowed_paths"]) or any(denied_path(x,s["denied_paths"]) or risky(x) for x in paths) or total>4*1024*1024 or any([r["path"] for r in obs[k]]!=sorted(r["path"] for r in obs[k]) for k in ("manifest","omitted")):raise Integrity("Repository scope or order invalid.")
def repo_snapshot(obs,t,rid,now):
    r={**base("snapshot",t["project_id"],t["task_id"],rid,now,actor=SYSTEM),"root_fingerprint":obs["root_fingerprint"],"head_commit":obs["head_commit"],"branch":None,
       "manifest":obs["manifest"],"omitted":obs["omitted"],"completeness":"bounded","observed_at":now}
    r["digest"]=subject_digest(r,"digest");return r
def repo_evidence(obs,t,sn,rid,now):
    return {**base("evidence",t["project_id"],t["task_id"],rid,now,actor=SYSTEM),"kind":"snapshot","source_ref":sn["record_id"],"snapshot_ref":sn["record_id"],"artifact_ref":None,
        "observed_at":now,"digest":digest(obs),"validity":"valid","classification":"INTERNAL","limitations":[*LIMITATIONS,"scope-binding:"+obs["scope_digest"]]}
def baseline(p,t,rid):
    sn=p.ref(rid,t["task_id"],"snapshot");s=current_scope(p,t)
    es=[r for r in p.family(t["task_id"],"evidence") if r["source_ref"]==rid and r["kind"]=="snapshot" and "scope-binding:"+s["digest"] in r["limitations"]]
    if len(es)!=1:raise Denied("Explicit Phase 4 baseline in current scope required.","POLICY_PROJECT_MISMATCH")
    return sn,es[0]
def changes(old,new,old_evidence,obs):
    a={r["path"]:r for r in old["manifest"]};b={r["path"]:r for r in new["manifest"]};out=[]
    uncertain={r["path"] for r in old["omitted"]+new["omitted"] if r["reason"]!="PATH_MISSING"}
    for path in sorted(set(a)|set(b)|uncertain):
        if path in uncertain:k="unknown"
        elif path not in a:k="added"
        elif path not in b:k="deleted"
        elif a[path]!=b[path]:k="modified"
        else:continue
        out.append({"path":path,"kind":k,"old_path":None,"scope_status":"unknown" if k=="unknown" else "baseline_changed"})
    drift=old_evidence["digest"]!=digest(obs)
    return out,"blocked" if drift or out else "unknown"
def command_gate(p,t,policy,pd,args,obs,now,root):
    validate_repository(obs["repository"],p,t,root);s=current_scope(p,t)
    if t["mode"]!="IMPLEMENT" or t["state"] not in ("APPROVED","IMPLEMENTING") or args["command_id"] not in policy["allowed_command_ids"] or "native_verification" not in s["allowed_operations"] or s["classification_limit"]!="INTERNAL":
        raise Denied("Synthetic command is not explicitly enabled for this mode, state, scope and policy.","MODE_MUTATION_DENIED")
    risk=highest(t["risk"],s["risk"],assess("native_verification",s["allowed_paths"])[0])
    if risk in policy["blocked_risks"] or risk!="R2":raise Denied("Only local R2 synthetic command admitted.","AUTHORITY_UNVERIFIED")
    repo=obs["repository"];sn,e=baseline(p,t,args["baseline_ref"])
    if e["digest"]!=digest(repo) or repo["omitted"] or any(r["kind"]!="tracked" for r in repo["manifest"]) or repo["directory"]["warnings"]:
        raise Conflict("Synthetic command requires a fresh complete-in-scope tracked-file baseline.","SCOPE_DRIFT")
    assert_fresh(p,t,[{**r,"kind":"unknown"} for r in repo["manifest"]])
    if args["command_id"]==APP_COMMAND:validate_application_observation(obs,p,t,root)
    a=live_approval(p,t,pd,now,policy["max_approval_hours"])
    return a
def validate_application_observation(obs,p,t,root):
    app=obs.get("application");repo=obs["repository"];scope=current_scope(p,t)
    keys={"schema","root_fingerprint","head_commit","tree_oid","branch_digest","index_sha256","original_blob_oid",
          "working_digest","variant","scope_path","change","scope_status","staged_change","unexpected_entries","app_bytes"}
    if not isinstance(app,dict) or set(app)!=keys or app["schema"]!="aserf.closed-application-fixture/v1":
        raise Integrity("Closed application observation missing.")
    variant=app["variant"]
    if not isinstance(variant,str) or variant not in APP_DIGESTS or app["working_digest"]!=APP_DIGESTS[variant]:
        raise Integrity("Unknown application fixture variant.")
    from .synthetic_application import SOURCES,ORIGINAL
    import hashlib
    old=hashlib.sha1(b"blob "+str(len(ORIGINAL)).encode()+b"\0"+ORIGINAL).hexdigest()
    tree=b"100644 "+APP_PATH.encode()+b"\0"+bytes.fromhex(old)
    tree_oid=hashlib.sha1(b"tree "+str(len(tree)).encode()+b"\0"+tree).hexdigest()
    if app["original_blob_oid"]!=old or app["tree_oid"]!=tree_oid or repo["index_digest"]!=digest({APP_PATH:{"oid":old,"mode":0o100644}}) or not dg(app["index_sha256"]) or any(not isinstance(app[k],str) or not re.fullmatch(r"[a-f0-9]{40}",app[k]) for k in ("head_commit","tree_oid")):
        raise Integrity("Application Git binding invalid.")
    if (scope["allowed_paths"]!=[APP_PATH] or app["scope_path"]!=APP_PATH or app["root_fingerprint"]!=root or
        app["head_commit"]!=repo["head_commit"] or app["branch_digest"]!=repo["branch_digest"] or
        app["staged_change"] is not False or app["unexpected_entries"] is not False or
        app["change"]!=("modified" if variant=="corrected" else "unchanged") or
        app["scope_status"]!=("accepted-closed-fixture" if variant=="corrected" else "unchanged-closed-fixture") or
        app["app_bytes"]!=len(SOURCES[variant]) or
        repo["manifest"]!=[{"path":APP_PATH,"kind":"tracked","digest":app["working_digest"],"size_bytes":app["app_bytes"]}] or
        repo["index_entries"]!=1 or repo["omitted"]):
        raise Integrity("Application scope and repository observations disagree.")

def expected_outcome(args,application=None):
    if args["command_id"]==APP_COMMAND:
        if not isinstance(application,dict) or application.get("variant") not in APP_DIGESTS:raise Integrity("Application provenance missing.")
        return "pass" if application["variant"]=="corrected" else "fail"
    return "pass" if args["args"]["left"]==args["args"]["right"] else "fail"

def validate_binding(b):
    if b is None:return
    if not isinstance(b,dict) or set(b)!={"launcher","interpreter","worker_digest","isolation"} or b["isolation"]!="user-net-mount-pid-empty-chroot-capdrop-v1" or not dg(b["worker_digest"]):raise Integrity("Executable binding invalid.")
    for k in ("launcher","interpreter"):
        x=b[k]
        if not isinstance(x,dict) or set(x)!={"path","digest"} or not isinstance(x["path"],str) or not x["path"].startswith("/usr/") or not dg(x["digest"]):raise Integrity("Executable identity invalid.")
def outcome_valid(o,expected=None):
    if not isinstance(o,dict) or set(o)!={"execution_status","check_outcome","process_exit_code","duration_ms","redacted","truncated","isolation_verified","reason"} or type(o["duration_ms"]) is not int or not 0<=o["duration_ms"]<=60000 or o["redacted"] is not True or type(o["truncated"]) is not bool or type(o["isolation_verified"]) is not bool or o["reason"] not in REASONS:raise Integrity("Synthetic receipt shape invalid.")
    status=o["execution_status"];rc=o["process_exit_code"];result=o["check_outcome"]
    if status in ("success","failed"):
        want="pass" if status=="success" else "fail"
        if result!=want or (expected is not None and expected!=want) or type(rc) is not int or rc!=(0 if want=="pass" else 1) or o["isolation_verified"] is not True or o["truncated"] or o["reason"]!=("SYNTHETIC_CHECK_PASS" if want=="pass" else "SYNTHETIC_CHECK_FAIL"):raise Integrity("Synthetic result/exit mismatch.")
    elif status not in ("blocked","timeout","interrupted","unknown","conflict") or rc is not None or o["isolation_verified"] or result!=("not_run" if status=="blocked" else "unknown"):
        raise Integrity("Nonexecuted or uncertain result cannot claim pass.")
def phase4_reduce(p,i,*,token,now,obs,policy,pd,root_fingerprint,registry):
    a=i["action"];args=i["args"];validate_args(a,args);t=p.task(i["task_id"]);pid=t["project_id"];tid=t["task_id"];rid=lambda k:k+"-"+token
    if i["expected_revision"]!=t["revision"]:raise Conflict("Task revision conflict.")
    if t["state"] in TERMINAL and a!="verification.abandon":raise Denied("Terminal metadata cannot advance.")
    if a in ("repo.capture","repo.diff","verification.prepare"):
        scope=current_scope(p,t)
        if "write_aserf_state" not in scope["allowed_operations"] or t["risk"] in policy["blocked_risks"] or t["risk"] in ("R3","R4") or scope["risk"] in ("R3","R4"):raise Denied("Phase 4 metadata capture requires admitted local write scope and risk.")
    if pending(p,tid) and a not in (INTERNAL,"verification.abandon"):raise Conflict("Pending invocation requires reconciliation.")
    if a in ("repo.capture","repo.diff"):
        validate_repository(obs,p,t,root_fingerprint);sn=repo_snapshot(obs,t,rid("repo-snapshot"),now);ev=repo_evidence(obs,t,sn,rid("repo-evidence"),now)
        records=[sn,ev];data={"snapshot_ref":sn["record_id"],"evidence_ref":ev["record_id"],"observation_digest":ev["digest"],"completeness":"bounded","manifest_count":len(sn["manifest"]),"omitted_count":len(sn["omitted"])}
        primary=sn["record_id"]
        if a=="repo.diff":
            old,oe=baseline(p,t,args["baseline_ref"]);delta,status=changes(old,sn,oe,obs)
            c={**base("changeset",pid,tid,rid("changeset"),now,actor=SYSTEM),"baseline_snapshot_ref":old["record_id"],"current_snapshot_ref":sn["record_id"],"diff_digest":digest({"old":oe["digest"],"new":ev["digest"],"changes":delta}),"changes":delta,"scope_status":status}
            records.append(c);data.update(changeset_ref=c["record_id"],scope_status=status,changes=delta);primary=c["record_id"]
        records.append(update_task(t,now));out=Outcome(records,data,primary)
    elif a=="verification.prepare":
        if pending(p):raise Conflict("Only one project invocation may remain pending.")
        is_app=args["command_id"]==APP_COMMAND
        if not isinstance(obs,dict) or set(obs)!=({"repository","binding","application"} if is_app else {"repository","binding"}):raise Integrity("Synthetic proposal binding invalid.")
        validate_binding(obs["binding"]);app=command_gate(p,t,policy,pd,args,obs,now,root_fingerprint)
        c=command_manifest(registry,args["command_id"]);sd=digest({"intent":i,"observation":obs,"catalog":c,"plan_approval":app["record_id"],"plan_subject":app["subject_digest"]})
        po={**base("policy-decision",pid,tid,rid("synthetic-policy"),now,actor=SYSTEM),"operation":"native_verification","path_refs":[],"command_id":args["command_id"],"risk":"R2","decision":"allow","reason_codes":["SYNTHETIC_ONLY"],"matched_rules":["fixed-command-opt-in","plan-current","local-command-confirmation"],"policy_digest":pd,"approval_subject_digest":sd,"required_approval_types":["plan","command"]}
        inv={**base("invocation",pid,tid,rid("invocation"),now,actor=SYSTEM),"command_id":args["command_id"],"command_version":VERSION,"argv_redacted":([c["executable"],*c["argv_template"]] if is_app else ARGV),
             "cwd_ref":".","policy_decision_ref":po["record_id"],"approval_refs":[app["record_id"]],"status":"pending","input_digest":sd,"started_at":None,"receipt_ref":None}
        data={"invocation_ref":inv["record_id"],"subject_digest":sd,"args":clone(args),"binding":clone(obs["binding"]),"repository_digest":digest(obs["repository"]),"plan_digest":p.ref(t["plan_ref"],tid,"plan")["digest"],"warning":"Pending synthetic-only command, not application verification; do not retry automatically."}
        if is_app:data.update(application=clone(obs["application"]),warning="Pending closed fixture native check, not general application acceptance.")
        out=Outcome([po,inv,update_task(t,now)],data,inv["record_id"])
    else:
        inv=p.ref(args["invocation_ref"],tid,"invocation")
        if inv["status"]!="pending":raise Conflict("Invocation is not pending; replay is prohibited.")
        if inv["command_id"] not in (COMMAND,APP_COMMAND):raise Denied("Use closed fixture reconciliation for this invocation.")
        if a=="verification.abandon":
            if obs is not None:raise Integrity("Abandon operation cannot supply an outcome.")
            result={"execution_status":"unknown","check_outcome":"unknown","process_exit_code":None,"duration_ms":0,"redacted":True,"truncated":False,"isolation_verified":False,"reason":"INVOCATION_UNCERTAIN"}
            started=inv["created_at"];ended=now;plan=p.ref(t["plan_ref"],tid,"plan");snap=current_scope(p,t)["baseline_snapshot_ref"]
        else:
            if not isinstance(obs,dict) or set(obs)!={"result","started_at","ended_at","pending_subject","plan_digest","snapshot_ref","expected_outcome"} or obs["pending_subject"]!=inv["input_digest"]:raise Integrity("Receipt subject binding invalid.")
            result=obs["result"];started=obs["started_at"];ended=obs["ended_at"];plan=p.ref(t["plan_ref"],tid,"plan");snap=obs["snapshot_ref"]
            baseline(p,t,snap)
            if obs["plan_digest"]!=plan["digest"] or obs["expected_outcome"] not in ("pass","fail"):raise Integrity("Receipt plan binding invalid.")
            outcome_valid(result,obs["expected_outcome"])
        if not instant(inv["created_at"])<=instant(started)<=instant(ended)<=instant(now):raise Integrity("Receipt timestamps invalid.")
        outcome_valid(result)
        rr={**base("verification-run",pid,tid,rid("synthetic-run"),now,actor=SYSTEM),"command_id":inv["command_id"],"command_version":VERSION,"plan_digest":plan["digest"],"snapshot_ref":snap,"invocation_ref":inv["record_id"],
           "execution_status":result["execution_status"],"check_outcome":result["check_outcome"],"process_exit_code":result["process_exit_code"],"started_at":started,"ended_at":ended,"duration_ms":result["duration_ms"],
           "parser_version":VERSION,"evidence_refs":[rid("synthetic-evidence")],"truncated":result["truncated"],"redacted":True,"reason_codes":[result["reason"]]}
        ev={**base("evidence",pid,tid,rid("synthetic-evidence"),now,actor=SYSTEM),"kind":"command-receipt","source_ref":rr["record_id"],"snapshot_ref":snap,"artifact_ref":None,"observed_at":ended,"digest":digest(result),
            "validity":"valid" if result["isolation_verified"] else "unknown","classification":"INTERNAL","limitations":APP_LIMITATIONS if inv["command_id"]==APP_COMMAND else ["synthetic-only","no-application-code-executed","not-criterion-evidence","raw-output-not-retained"]}
        updated={**inv,"revision":inv["revision"]+1,"status":"reconciled" if result["execution_status"] in ("success","failed","blocked") else "unknown","started_at":started if a==INTERNAL else None,"receipt_ref":rr["record_id"]}
        out=Outcome([updated,rr,ev,update_task(t,now)],{"run_ref":rr["record_id"],"invocation_ref":inv["record_id"],"execution_status":rr["execution_status"],"check_outcome":rr["check_outcome"],"evidence_refs":rr["evidence_refs"],"synthetic_only":True,"isolation_verified":result["isolation_verified"]},rr["record_id"],[result["reason"]])
    if a in (INTERNAL,"verification.abandon") and inv["command_id"]==APP_COMMAND:
        out.data.update(command_id=APP_COMMAND,closed_fixture_native_check=True,application_verified=False)
    for r in out.records:registry.validate(r["schema"].split(".")[1].split("/")[0],r)
    return out
