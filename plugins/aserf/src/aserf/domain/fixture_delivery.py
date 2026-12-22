"""Closed, signed synthetic IMPLEMENT workflow; canonical reducer and replay.
No external I/O except optional cryptographic verification over supplied bytes.
"""
from __future__ import annotations
import re
from datetime import timedelta
from .errors import Invalid,Denied,Conflict,Integrity,Unavailable,AserfError
from .jsoncodec import digest,clone,canonical_bytes
from .governance import (base,update_task,Outcome,SYSTEM,current_scope,snapshot_for,requirements,plan_validate,
                         live_approval,instant,freshness,denied_path)
from .delivery import age_current,open_blockers,gate
from .verification import (validate_repository,validate_application_observation,validate_binding,pending,
                           repo_snapshot,repo_evidence,outcome_valid)
from .synthetic_application import COMMAND,PATH,DIGESTS,ORIGINAL

ACTIONS={"fixture.enroll","fixture.revoke","fixture.mutate","fixture.verify","fixture.review","fixture.trace","fixture.ready","fixture.complete","fixture.reconcile"}
INTERNAL="fixture.finish"
EFFECTS={"fixture.mutate","fixture.verify"}
MUTATION_COMMAND="synthetic.fixture.mutate"
VERIFY_COMMAND="synthetic.fixture.verify"
CONTRACT="Correct the closed synthetic fixture total function to multiply unit cents by quantity."
CRITERIA={"fixture-change-v1":"The exact approved fixture change is mediated and accepted with unchanged Git HEAD and staged index.",
          "fixture-native-v1":"The four fixed native application assertions pass against the accepted corrected fixture.",
          "fixture-review-v1":"A distinct enrolled synthetic reviewer key signs approval of the current accepted change and native check."}
OPS={"read_workspace","write_aserf_state","mutate_application","native_verification"}
LIMITS=["closed-one-file-synthetic-application-only","synthetic-key-role-separation-not-human-identity","no-general-application-or-production-claim"]
HEX=re.compile(r"^[0-9a-f]+$")
NONCE=re.compile(r"^[A-Za-z0-9_-]{16,64}$")
FIELDS={"fixture.enroll":{"approver_key","reviewer_key"},"fixture.revoke":{"role"},
        "fixture.mutate":{"issued_at","expires_at","nonce","signature"},"fixture.verify":set(),
        "fixture.review":{"issued_at","expires_at","nonce","signature","disposition"},"fixture.trace":set(),
        "fixture.ready":set(),"fixture.complete":set(),"fixture.reconcile":{"invocation_ref"},INTERNAL:{"invocation_ref"}}

def hexvalue(v,n):return isinstance(v,str) and len(v)==n and HEX.fullmatch(v) is not None
def require(ok,msg):
    if not ok:raise Denied(msg)
def validate_args(a,args):
    if not isinstance(args,dict) or set(args)!=FIELDS[a]:raise Invalid("Closed fixture action fields required.")
    if a=="fixture.enroll" and (not all(hexvalue(args[k],64) for k in ("approver_key","reviewer_key")) or args["approver_key"]==args["reviewer_key"]):
        raise Invalid("Two distinct raw Ed25519 public keys required.")
    if a=="fixture.revoke" and args["role"] not in ("approver","reviewer"):raise Invalid("Unknown synthetic role.")
    if a in ("fixture.mutate","fixture.review"):
        if not hexvalue(args["signature"],128) or not isinstance(args["nonce"],str) or not NONCE.fullmatch(args["nonce"]):raise Invalid("Invalid detached signature or nonce.")
        for k in ("issued_at","expires_at"):
            if not isinstance(args[k],str) or len(args[k])>40:raise Invalid("Invalid signature validity time.")
            try:instant(args[k])
            except (ValueError,TypeError):raise Invalid("Invalid signature validity time.") from None
        if a=="fixture.review" and args["disposition"] not in ("approve","reject"):raise Invalid("Review must approve or reject.")
    if a in ("fixture.reconcile",INTERNAL) and (not isinstance(args["invocation_ref"],str) or not re.fullmatch(r"invocation-[0-9a-f]{32}",args["invocation_ref"])):
        raise Invalid("Exact fixture invocation ref required.")

def crypto_available():
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        return Ed25519PublicKey is not None
    except ImportError:return False

def verify_signature(key,subject,signature):
    if not crypto_available():raise Unavailable("Optional Ed25519 verification backend unavailable.")
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    try:Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(bytes.fromhex(signature),canonical_bytes(subject))
    except (InvalidSignature,ValueError):raise Denied("Synthetic role signature did not verify.","AUTHORITY_UNVERIFIED") from None

def by_event(prior,tid,event):
    return [x for x in prior if x["data"].get("fixture_task")==tid and x["data"].get("fixture_event")==event]
def last(prior,tid,event):
    found=by_event(prior,tid,event)
    if not found:raise Denied("Required fixture provenance missing: "+event)
    return found[-1]["data"]
def has(prior,tid,event):return bool(by_event(prior,tid,event))
def trusted(prior,tid):
    trust=last(prior,tid,"enroll")
    if by_event(prior,tid,"revoke"):raise Denied("Synthetic authority revoked.","AUTHORITY_UNVERIFIED")
    return trust

def exact_contract(p,t,pd,policy,now):
    s=current_scope(p,t);plan=p.ref(t["plan_ref"],t["task_id"],"plan")
    require(COMMAND in policy["allowed_command_ids"] and t["mode"]=="IMPLEMENT" and t["risk"]=="R2" and t["risk"] not in policy["blocked_risks"],
            "Closed synthetic IMPLEMENT R2 project required.")
    require(s["allowed_paths"]==[PATH] and set(s["allowed_operations"])==OPS and s["classification_limit"]=="INTERNAL" and not denied_path(PATH,s["denied_paths"]) and s["risk"]=="R2",
            "Exact fixture mutation and verification scope required.")
    rs=requirements(p,t);require(len(rs)==1,"Exactly one closed fixture requirement required.")
    r=rs[0];cs=r["acceptance_criteria"]
    require(r["kind"]=="functional" and r["statement"]==CONTRACT and r["status"]=="proposed" and len(cs)==3 and
            {c["evidence_kind"] for c in cs}==set(CRITERIA) and all(c["required"] is True and c["statement"]==CRITERIA.get(c["evidence_kind"]) for c in cs),
            "Exact closed fixture acceptance contract required.")
    plan_validate(p,t,plan,pd)
    require(len(plan["steps"])==1 and plan["steps"][0]["affected_paths"]==[PATH],"Exact single fixture plan step required.")
    sn=snapshot_for(p,t)
    require(sn["manifest"]==[{"path":PATH,"kind":"unknown","digest":DIGESTS["defective"],"size_bytes":len(ORIGINAL)}],
            "Scope must bind original defective fixture, not pre-seeded corrected source.")
    approval=live_approval(p,t,pd,now,policy["max_approval_hours"])
    return s,plan,r,sn,approval

def validate_obs(o,p,t,root):
    if not isinstance(o,dict) or set(o)!={"application","repository","binding","crypto"} or type(o["crypto"]) is not bool:raise Integrity("Fixture observation invalid.")
    validate_repository(o["repository"],p,t,root);validate_application_observation(o,p,t,root);validate_binding(o["binding"])
    return o["application"]

def compare_change(before,after):
    keys={"variant","working_digest","change","scope_status","app_bytes"}
    return (before["variant"]=="defective" and after["variant"]=="corrected" and
            {k:v for k,v in before.items() if k not in keys}=={k:v for k,v in after.items() if k not in keys})

def live_signature(permit,now):
    try:
        issued=instant(permit["issued_at"]);expires=instant(permit["expires_at"]);current=instant(now)
        return issued<=current and expires-current>=timedelta(seconds=10) and expires-issued<=timedelta(hours=1)
    except (ValueError,TypeError,KeyError):return False

def check_history(prior,tid):
    require(not has(prior,tid,"uncertain"),"Uncertain fixture effect; promotion permanently blocked; preserve and create new task.")
def proof(p,t,prior,obs,pd,now,policy,root):
    s,plan,r,sn,approval=exact_contract(p,t,pd,policy,now);app=validate_obs(obs,p,t,root);tid=t["task_id"]
    check_history(prior,tid);trust=trusted(prior,tid)
    permit=last(prior,tid,"mutate-pending")
    require(live_signature(permit["signed_subject"],now) and permit["plan_approval_ref"]==approval["record_id"] and permit["trust_ref"]==trust["trust_ref"],
            "Signed mutation permit stale or revoked.")
    verify_signature(trust["approver_key"],permit["signed_subject"],permit["signature"])
    mutation=last(prior,tid,"mutated")
    require(mutation["after"]==app and mutation["repository_digest"]==digest(obs["repository"]) and mutation["pending_ref"]==permit["invocation_ref"] and age_current(now,mutation["recorded_at"]),
            "Current fixture does not bind completed mediated change.")
    c=p.ref(mutation["changeset_ref"],tid,"changeset");require(c["scope_status"]=="pass","Accepted change required.")
    return trust,permit,mutation,s,plan,r,approval

def review_proof(p,t,prior,obs,pd,now,policy,root):
    trust,permit,mutation,s,plan,r,approval=proof(p,t,prior,obs,pd,now,policy,root)
    result=last(prior,t["task_id"],"verified")
    run=p.ref(result["run_ref"],t["task_id"],"verification-run")
    require(run["check_outcome"]=="pass" and run["command_id"]==VERIFY_COMMAND and run["execution_status"]=="success" and age_current(now,run["ended_at"]) and
            result["changeset_ref"]==mutation["changeset_ref"] and result["repository_digest"]==digest(obs["repository"]) and result["working_digest"]==obs["application"]["working_digest"] and run["plan_digest"]==plan["digest"],
            "Current passed mediated native check required.")
    return trust,permit,mutation,result,run,s,plan,r,approval

def signing_subject(action,args,p,t,prior,obs,pd,now,policy,root):
    s,plan,r,sn,ap=exact_contract(p,t,pd,policy,now);app=validate_obs(obs,p,t,root);tid=t["task_id"]
    trust=trusted(prior,tid);check_history(prior,tid)
    role="approver" if action=="fixture.mutate" else "reviewer"
    base_fields={"domain":"aserf.fixture-role-signature/v1","purpose":action,"role":role,"project_id":t["project_id"],"task_id":tid,
        "root_fingerprint":root,"trust_ref":trust["trust_ref"],"key_digest":digest(trust[role+"_key"]),"scope_digest":s["digest"],
        "plan_digest":plan["digest"],"requirement_digest":digest(r),"policy_digest":pd,"plan_approval_ref":ap["record_id"],
        "issued_at":args["issued_at"],"expires_at":args["expires_at"],"nonce":args["nonce"]}
    if action=="fixture.mutate":
        require(t["state"]=="APPROVED" and app["variant"]=="defective" and freshness(p,t,[{**x,"kind":"unknown"} for x in obs["repository"]["manifest"]]),"Original approved fixture required.")
        require(not has(prior,tid,"mutate-pending"),"Fixture mutation may be attempted only once.")
        base_fields.update(original_observation=app,repository_digest=digest(obs["repository"]),expected_after_digest=DIGESTS["corrected"])
    else:
        require(t["state"]=="REVIEWING","Signed review requires REVIEWING.")
        trust,permit,mutation,result,run,*_=review_proof(p,t,prior,obs,pd,now,policy,root)
        require(not has(prior,tid,"review"),"One signed review per closed fixture task; rejection is final for this task.")
        base_fields.update(changeset_ref=mutation["changeset_ref"],change_digest=digest(p.ref(mutation["changeset_ref"],tid,"changeset")),
                           native_run_ref=run["record_id"],native_run_digest=digest(run),working_digest=app["working_digest"],
                           repository_digest=digest(obs["repository"]),disposition=args["disposition"])
    require(live_signature(base_fields,now),"Signature validity interval expired, future or exceeds one hour.")
    require(not any(x["data"].get("signed_subject",{}).get("nonce")==args["nonce"] for x in prior),"Signature nonce already used.")
    return base_fields,trust[role+"_key"]

def reduction(p,i,*,token,now,obs,policy,pd,root,registry,prior):
    a=i["action"];args=i["args"];validate_args(a,args);t=p.task(i["task_id"]);tid=t["task_id"];pid=t["project_id"];rid=lambda k:k+"-"+token
    if i["expected_revision"]!=t["revision"]:raise Conflict("Fixture task revision changed.")
    require(t["state"] not in ("COMPLETED","CANCELLED"),"Terminal task cannot change.")
    prefix={"fixture_task":tid};records=[];reasons=[];newstate=t["state"]
    if a=="fixture.revoke":
        require(obs is None,"Revocation requires no repository observations.")
        trust=trusted(prior,tid);primary=t["record_id"]
        data={**prefix,"fixture_event":"revoke","trust_ref":trust["trust_ref"],"role":args["role"],"authority_revoked":True}
    elif a in (INTERNAL,"fixture.reconcile"):
        inv=p.ref(args["invocation_ref"],tid,"invocation")
        require(inv["command_id"] in (MUTATION_COMMAND,VERIFY_COMMAND) and inv["status"]=="pending","Exact pending fixture invocation required.")
        kind="mutate" if inv["command_id"]==MUTATION_COMMAND else "verify";start=last(prior,tid,kind+"-pending")
        require(start["invocation_ref"]==inv["record_id"] and start["subject_digest"]==inv["input_digest"],"Pending receipt binding invalid.")
        if a=="fixture.reconcile":
            require(obs is None,"Reconciliation is nonexecuting.");status="unknown";post=None;result=None
        else:
            if not isinstance(obs,dict) or set(obs)!={"pending_subject","status","post","result","archived_digest","started_at","ended_at"} or obs["pending_subject"]!=inv["input_digest"]:raise Integrity("Fixture finish binding invalid.")
            status=obs["status"];post=obs["post"];result=obs["result"]
            require(status in ("success","failed","unknown"),"Unknown fixture effect status.")
            require(instant(inv["created_at"])<=instant(obs["started_at"])<=instant(obs["ended_at"])<=instant(now),"Fixture receipt times invalid.")
        primary=None
        if status=="success" and kind=="mutate":
            app=validate_obs(post,p,t,root)
            require(compare_change(start["before"],app) and obs["archived_digest"]==DIGESTS["defective"] and result is None,"Mediated mutation outcome inconsistent.")
            require({k:v for k,v in start["observation"]["repository"].items() if k!="manifest"}==
                    {k:v for k,v in post["repository"].items() if k!="manifest"},"Repository metadata changed outside exact fixture manifest.")
            s,plan,r,sn,approval=exact_contract(p,t,pd,policy,now)
            require(start["plan_approval_ref"]==approval["record_id"] and live_signature(start["signed_subject"],now),"Mutation authority expired.")
            old=p.ref(start["before_snapshot_ref"],tid,"snapshot")
            sn2=repo_snapshot(post["repository"],t,rid("fixture-snapshot"),now);e=repo_evidence(post["repository"],t,sn2,rid("fixture-evidence"),now)
            delta=[{"path":PATH,"kind":"modified","old_path":None,"scope_status":"expected"}]
            c={**base("changeset",pid,tid,rid("fixture-changeset"),now,actor=SYSTEM),"baseline_snapshot_ref":old["record_id"],"current_snapshot_ref":sn2["record_id"],
               "diff_digest":digest({"before":start["before"],"after":app,"invocation":inv["record_id"],"changes":delta}),"changes":delta,"scope_status":"pass"}
            records=[sn2,e,c];primary=c["record_id"];newstate="VERIFYING"
            data={**prefix,"fixture_event":"mutated","changeset_ref":primary,"snapshot_ref":sn2["record_id"],"pending_ref":inv["record_id"],"after":app,
                  "repository_digest":digest(post["repository"]),"recorded_at":now,"outcome":"success","application_verified":False}
        elif kind=="verify" and status in ("success","failed"):
            app=validate_obs(post,p,t,root);outcome_valid(result,"pass")
            require(status=="success" and result["check_outcome"]=="pass" and post==start["observation"],"Only conclusive corrected fixture pass can be accepted.")
            trust,permit,mutation,s,plan,r,approval=proof(p,t,prior,post,pd,now,policy,root)
            require(start["changeset_ref"]==mutation["changeset_ref"],"Verification changed scope.")
            rr={**base("verification-run",pid,tid,rid("fixture-run"),now,actor=SYSTEM),"command_id":VERIFY_COMMAND,"command_version":"1.0.0",
                "plan_digest":plan["digest"],"snapshot_ref":mutation["snapshot_ref"],"invocation_ref":inv["record_id"],"execution_status":result["execution_status"],"check_outcome":result["check_outcome"],
                "process_exit_code":result["process_exit_code"],"started_at":obs["started_at"],"ended_at":obs["ended_at"],"duration_ms":result["duration_ms"],"parser_version":"1.0.0",
                "evidence_refs":[rid("fixture-native-evidence")],"truncated":False,"redacted":True,"reason_codes":[result["reason"]]}
            ev={**base("evidence",pid,tid,rid("fixture-native-evidence"),now,actor=SYSTEM),"kind":"command-receipt","source_ref":rr["record_id"],"snapshot_ref":mutation["snapshot_ref"],
                "artifact_ref":None,"observed_at":obs["ended_at"],"digest":digest({"result":result,"pending":inv["input_digest"],"after":app}),"validity":"valid",
                "classification":"INTERNAL","limitations":LIMITS}
            records=[rr,ev];primary=rr["record_id"];newstate="REVIEWING"
            data={**prefix,"fixture_event":"verified","run_ref":primary,"evidence_refs":[ev["record_id"]],"changeset_ref":mutation["changeset_ref"],
                  "repository_digest":digest(post["repository"]),"working_digest":app["working_digest"],"outcome":"success","check_outcome":"pass","isolation_verified":True,"application_verified":False}
        else:
            # Never infer success from restored bytes after interruption, even if they happen to match.
            d={**base("decision",pid,tid,rid("fixture-uncertain"),now,actor=SYSTEM),"question":"Reconcile uncertain closed fixture effect",
               "alternatives":["preserve-and-stop"],"rationale":"No conclusive in-session effect receipt; no retry or automatic rollback.",
               "selected_option":"preserve-and-stop","status":"proposed","source_refs":[inv["record_id"]],"supersedes":None,"approval_ref":None}
            records=[d];primary=d["record_id"];data={**prefix,"fixture_event":"uncertain","pending_ref":inv["record_id"],"outcome":"unknown","application_verified":False}
        records.append({**inv,"revision":inv["revision"]+1,"status":"reconciled" if status=="success" else "unknown","started_at":obs["started_at"] if a==INTERNAL else None,"receipt_ref":primary})
    else:
        s,plan,r,sn,approval=exact_contract(p,t,pd,policy,now);app=validate_obs(obs,p,t,root)
        require(not pending(p),"Pending invocation blocks fixture actions.")
        check_history(prior,tid)
        if a=="fixture.enroll":
            require(t["state"]=="APPROVED" and app["variant"]=="defective" and obs["crypto"] and not has(prior,tid,"enroll"),"Fresh original fixture and explicit synthetic enrollment required.")
            d={**base("decision",pid,tid,rid("fixture-trust"),now),"question":"Enroll distinct synthetic test public keys",
               "alternatives":["enroll-test-keys"],"rationale":"Owner-confirmed local synthetic roles, no human identity claim.",
               "selected_option":"enroll-test-keys","status":"approved","source_refs":[approval["record_id"]],"supersedes":None,"approval_ref":approval["record_id"]}
            primary=d["record_id"];records=[d];data={**prefix,"fixture_event":"enroll","trust_ref":primary,**clone(args),"human_identity_verified":False}
        elif a in EFFECTS:
            kind="mutate" if a=="fixture.mutate" else "verify";is_mut=kind=="mutate"
            if is_mut:
                subject,key=signing_subject(a,args,p,t,prior,obs,pd,now,policy,root);verify_signature(key,subject,args["signature"])
                trust=trusted(prior,tid);old=repo_snapshot(obs["repository"],t,rid("fixture-original-snapshot"),now);records=[old,repo_evidence(obs["repository"],t,old,rid("fixture-original-evidence"),now)]
                newstate="IMPLEMENTING";data={**prefix,"fixture_event":"mutate-pending","signed_subject":subject,"signature":args["signature"],"trust_ref":trust["trust_ref"],"plan_approval_ref":approval["record_id"],
                    "before":app,"before_snapshot_ref":old["record_id"],"observation":obs}
            else:
                require(t["state"]=="VERIFYING" and not has(prior,tid,"verify-pending"),"Current accepted fixture requires one verification attempt.")
                trust,permit,mutation,*_=proof(p,t,prior,obs,pd,now,policy,root)
                data={**prefix,"fixture_event":"verify-pending","changeset_ref":mutation["changeset_ref"],"observation":obs}
            sd=digest({"intent":i,"observation":obs,"plan_approval":approval["record_id"],"data":data})
            cmd=MUTATION_COMMAND if is_mut else VERIFY_COMMAND
            po={**base("policy-decision",pid,tid,rid("fixture-policy"),now,actor=SYSTEM),"operation":"mutate_application" if is_mut else "native_verification","path_refs":[PATH],
                "command_id":cmd,"risk":"R2","decision":"allow","reason_codes":["CLOSED_SYNTHETIC_FIXTURE"],"matched_rules":["exact-closed-fixture","signed-synthetic-authority","local-confirmation"],
                "policy_digest":pd,"approval_subject_digest":sd,"required_approval_types":["plan","fixture-signed-permit"]}
            inv={**base("invocation",pid,tid,rid("invocation"),now,actor=SYSTEM),"command_id":cmd,"command_version":"1.0.0","argv_redacted":["[fixed-fixture-operation]"],
                "cwd_ref":".","policy_decision_ref":po["record_id"],"approval_refs":[approval["record_id"]],"status":"pending","input_digest":sd,"started_at":None,"receipt_ref":None}
            records.extend([po,inv]);primary=inv["record_id"];data.update(invocation_ref=primary,subject_digest=sd,outcome="pending")
        else:
            trust,permit,mutation,result,run,s,plan,r,approval=review_proof(p,t,prior,obs,pd,now,policy,root)
            if a=="fixture.review":
                subject,key=signing_subject(a,args,p,t,prior,obs,pd,now,policy,root);verify_signature(key,subject,args["signature"])
                yes=args["disposition"]=="approve";review={**base("review",pid,tid,rid("fixture-review"),now,actor=SYSTEM),"reviewer":{"kind":"system","ref":"synthetic-reviewer-"+digest(key)[7:39]},
                    "changeset_ref":mutation["changeset_ref"],"evidence_refs":run["evidence_refs"],"finding_refs":[] if yes else [rid("fixture-finding")],
                    "disposition":"approved" if yes else "changes_required","independence_status":"verified"}
                ev={**base("evidence",pid,tid,rid("fixture-review-evidence"),now,actor=SYSTEM),"kind":"review","source_ref":review["record_id"],"snapshot_ref":mutation["snapshot_ref"],
                    "artifact_ref":None,"observed_at":now,"digest":digest({"subject":subject,"signature":args["signature"],"review":review}),"validity":"valid","classification":"INTERNAL","limitations":LIMITS}
                records=[review,ev];primary=review["record_id"]
                if not yes:records.append({**base("finding",pid,tid,rid("fixture-finding"),now,actor=SYSTEM),"review_ref":primary,"severity":"high","statement":"Synthetic reviewer rejected exact fixture delivery.",
                    "evidence_refs":[ev["record_id"]],"requirement_refs":[r["record_id"]],"status":"open","disposition_ref":None})
                data={**prefix,"fixture_event":"review","review_ref":primary,"review_evidence_ref":ev["record_id"],"signed_subject":subject,"signature":args["signature"],"disposition":review["disposition"],"human_identity_verified":False}
            else:
                rev=last(prior,tid,"review");review=p.ref(rev["review_ref"],tid,"review")
                require(review["disposition"]=="approved" and live_signature(rev["signed_subject"],now) and age_current(now,review["created_at"]) and not open_blockers(p,t) and p.latest(tid,"review")==review,
                        "Current approved distinct synthetic reviewer and no open findings required.")
                verify_signature(trust["reviewer_key"],rev["signed_subject"],rev["signature"])
                require(rev["signed_subject"]["native_run_ref"]==run["record_id"] and rev["signed_subject"]["changeset_ref"]==mutation["changeset_ref"] and rev["signed_subject"]["plan_approval_ref"]==approval["record_id"],"Review subject drift.")
                linkage=digest({"change":mutation["changeset_ref"],"run":run["record_id"],"review":review["record_id"],"scope":s["digest"],"plan":plan["digest"],"repo":digest(obs["repository"]),"trust":trust["trust_ref"],"approval":approval["record_id"]})
                if a=="fixture.trace":
                    require(t["state"]=="REVIEWING" and not has(prior,tid,"trace"),"Trace requires untraced REVIEWING task.")
                    for c in sorted(r["acceptance_criteria"],key=lambda x:x["criterion_id"]):
                        records.append({**base("trace-link",pid,tid,rid("fixture-trace-"+str(len(records))),now,actor=SYSTEM),"requirement_ref":r["record_id"],"criterion_ref":c["criterion_id"],
                            "plan_step_ref":plan["steps"][0]["step_id"],"changeset_ref":mutation["changeset_ref"],"evidence_refs":[*run["evidence_refs"],rev["review_evidence_ref"]],
                            "review_ref":review["record_id"],"outcome":"pass","reason":"EXACT_SYNTHETIC_CRITERION_MET"})
                    primary=records[0]["record_id"];data={**prefix,"fixture_event":"trace","trace_refs":[x["record_id"] for x in records],"binding":linkage}
                else:
                    tr=last(prior,tid,"trace");require(tr["binding"]==linkage and len(tr["trace_refs"])==3 and all(age_current(now,p.ref(ref,tid,"trace-link")["created_at"]) for ref in tr["trace_refs"]),"Trace stale or missing.")
                    if a=="fixture.ready":
                        require(t["state"]=="REVIEWING","Readiness requires REVIEWING.");newstate="READY_TO_COMPLETE";primary=t["record_id"];data={**prefix,"fixture_event":"ready","binding":linkage,"delivery_ready":True}
                    else:
                        ready=by_event(prior,tid,"ready");require(t["state"]=="READY_TO_COMPLETE" and ready and ready[-1]["revision"]==t["revision"] and ready[-1]["data"]["binding"]==linkage,"Exact readiness revision and binding required.")
                        sn2=repo_snapshot(obs["repository"],t,rid("fixture-final-snapshot"),now)
                        co={**base("completion",pid,tid,rid("fixture-completion"),now,actor=SYSTEM),"mode":"IMPLEMENT","final_snapshot_ref":sn2["record_id"],"changeset_ref":mutation["changeset_ref"],
                            "trace_refs":tr["trace_refs"],"review_refs":[review["record_id"]],"outcome":"completed","gate_results":[gate(g,"pass","EXACT_CLOSED_SYNTHETIC_PROOF") for g in ("G02","G03","G04","G05","G06","G07","G08","G09","G14")],"limitations":LIMITS}
                        records=[sn2,co];primary=co["record_id"];newstate="COMPLETED";data={**prefix,"fixture_event":"completed","completion_ref":primary,"outcome":"completed","APPLICATION_SCOPE":"closed-synthetic-only","application_verified":True,"human_identity_verified":False}
    records.append(update_task(t,now,state=newstate))
    for r in records:registry.validate(r["schema"].split(".")[1].split("/")[0],r)
    return Outcome(records,data,primary,reasons)
