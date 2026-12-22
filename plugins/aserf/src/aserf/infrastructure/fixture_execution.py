"""Pending-first closed fixture effects; Linux exchange retains displaced bytes."""
import ctypes, errno, os, stat
from ..domain.errors import AserfError,Denied,Conflict,Integrity,Unavailable
from ..domain.jsoncodec import digest
from ..domain.fixture_delivery import (EFFECTS,INTERNAL,MUTATION_COMMAND,VERIFY_COMMAND,crypto_available,
    exact_contract,live_signature,verify_signature,trusted,proof)
from ..domain.synthetic_application import PATH,ORIGINAL,CORRECTED,DIGESTS
from ..domain.verification import pending
from .application_fixture import observe_application
from .application_runner import application_binding,execute_application
from .repository import observe_repository
from .filesystem import no_link,sync_dir
from .recovery import exists
from .governance_store import Consent,proposal_digest,token_for

def observe(store,p,t):
    return {"application":observe_application(store.project,p,t),"repository":observe_repository(store.project,p,t),
            "binding":application_binding(),"crypto":crypto_available()}

def exchange(a,b):
    """Atomic same-filesystem Linux rename exchange; no overwrite fallback."""
    if os.name!="posix":raise Unavailable("Atomic Linux exchange unavailable.")
    libc=ctypes.CDLL(None,use_errno=True)
    fn=getattr(libc,"renameat2",None)
    if fn is None:raise Unavailable("Atomic Linux exchange unavailable.")
    fn.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];fn.restype=ctypes.c_int
    if fn(-100,os.fsencode(a),-100,os.fsencode(b),2)!=0:
        raise OSError(ctypes.get_errno(),"Atomic exchange failed; retain candidate and inspect.")

def mutate(store,p,t,receipt):
    g=store.guard;dest=".aserf/runtime/fixture-effects";slot=dest+"/"+receipt["invocation_ref"]
    if not exists(g,dest):g.mkdir_new(dest);sync_dir(g.target(".aserf/runtime"))
    g.mkdir_new(slot);tmp=slot+"/retained-source";g.write_new(tmp,CORRECTED)
    original=no_link(g.target(PATH),directory=False)
    if original.st_mode&0o7000:raise Denied("Special fixture mode denied.")
    os.chmod(g.target(tmp),stat.S_IMODE(original.st_mode))
    with open(g.target(tmp),"rb") as f:os.fsync(f.fileno())
    sync_dir(g.target(slot));sync_dir(g.target(dest))
    store._hit("fixture_before_exchange")
    # Recheck immediately; external noncooperative writers remain outside assurance.
    if observe(store,p,t)!=receipt["observation"] or g.read(PATH,max_bytes=512)!=ORIGINAL:
        raise Conflict("Confirmed fixture changed before atomic exchange.")
    current=no_link(g.target(PATH),directory=False)
    if (current.st_dev,current.st_ino,current.st_mode)!=(original.st_dev,original.st_ino,original.st_mode):
        raise Conflict("Fixture inode or mode changed.")
    exchange(g.target(tmp),g.target(PATH))
    sync_dir(g.target(slot));sync_dir(g.root)
    store._hit("fixture_after_exchange")
    # Unknown displaced contents are retained, not discarded or automatically restored.
    if g.read(tmp,max_bytes=512)!=ORIGINAL or g.read(PATH,max_bytes=512)!=CORRECTED:
        raise Conflict("Exchanged bytes conflict; preserve retained file and stop.")
    return DIGESTS["defective"]

def execute(store,intent,receipt):
    if intent["action"] not in EFFECTS or receipt.replayed:raise Denied("Replayed or non-fixture effects cannot launch.")
    with store._lock():
        scan=store._scan();stored=store._receipt(scan,intent)
        if not stored or stored[0].data!=receipt.data or stored[0].transaction_id!=receipt.transaction_id:raise Integrity("Pending fixture receipt mismatch.")
        p=scan.projection;t=p.task(intent["task_id"]);v=receipt.data;inv=p.ref(v["invocation_ref"],t["task_id"],"invocation")
        if inv["status"]!="pending" or t["revision"]!=receipt.task_revision or len(pending(p))!=1 or store._pending()[0]:raise Conflict("Fixture invocation not uniquely current.")
        prior=[{"data":r.data,"revision":r.task_revision} for _,r,_ in scan.requests.values()]
        started=store.clock.now();status="unknown";post=None;result=None;archived=None
        try:
            current=observe(store,p,t)
            if current!=v["observation"]:raise Conflict("Fixture drift before execution.")
            s,plan,r,sn,approval=exact_contract(p,t,store.project.policy_digest,store.project.policy,started)
            if intent["action"]=="fixture.mutate":
                trust=trusted(prior,t["task_id"])
                if approval["record_id"]!=v["plan_approval_ref"] or trust["trust_ref"]!=v["trust_ref"] or not live_signature(v["signed_subject"],started):raise Denied("Mutation authority not current.")
                verify_signature(trust["approver_key"],v["signed_subject"],v["signature"])
                archived=mutate(store,p,t,v);post=observe(store,p,t)
                if not live_signature(v["signed_subject"],store.clock.now()):raise Denied("Mutation authority expired.")
                status="success"
            else:
                proof(p,t,prior,current,store.project.policy_digest,started,store.project.policy,store.guard.fingerprint)
                result=execute_application("corrected",5,current["binding"]);post=observe(store,p,t)
                if post==current and result["execution_status"]=="success" and result["check_outcome"]=="pass":
                    proof(p,t,prior,post,store.project.policy_digest,store.clock.now(),store.project.policy,store.guard.fingerprint)
                    status="success"
        except (AserfError,OSError):
            status="unknown";post=None
        ended=store.clock.now()
        finish={**intent,"action":INTERNAL,"request_id":"fixture-finish-"+token_for(intent),"expected_revision":t["revision"],"args":{"invocation_ref":inv["record_id"]}}
        observed={"pending_subject":inv["input_digest"],"status":status,"post":post,"result":result,
                  "archived_digest":archived,"started_at":started,"ended_at":ended}
        store._validate_intent(finish)
        return store._commit_locked(finish,Consent(proposal_digest(finish,observed),True),internal=True,observed=observed)

def inspect(store,tid,kind,args):
    from ..domain.fixture_delivery import CONTRACT,CRITERIA,signing_subject,validate_args
    if kind=="fixture-contract":
        if tid is not None or args:raise Denied("Fixture contract needs no task or args.")
        return {"requirement_kind":"functional","requirement_statement":CONTRACT,"criteria":[{"evidence_kind":k,"statement":v,"required":True} for k,v in CRITERIA.items()],
                "authority":False,"scope":"closed-synthetic-only","crypto_available":crypto_available()}
    scan=store._scan();p=scan.projection;t=p.task(tid);prior=[{"data":r.data,"revision":r.task_revision} for _,r,_ in scan.requests.values()]
    if kind=="fixture-signing-subject":
        if not isinstance(args,dict) or args.get("action") not in ("fixture.mutate","fixture.review"):raise Denied("Exact fixture signature purpose required.")
        a=args["action"];params={k:v for k,v in args.items() if k!="action"};params["signature"]="0"*128;validate_args(a,params)
        if pending(p) or any(store._pending()):raise Conflict("Pending or locked state prevents signing subject.")
        subject,key=signing_subject(a,params,p,t,prior,observe(store,p,t),store.project.policy_digest,store.clock.now(),store.project.policy,store.guard.fingerprint)
        return {"subject":subject,"subject_digest":digest(subject),"authority":False}
    if args:raise Denied("Fixture status takes no arguments.")
    return {"task":t,"fixture_receipts":[x["data"] for x in prior if x["data"].get("fixture_task")==tid],"historical_only":True,"authority":False}
