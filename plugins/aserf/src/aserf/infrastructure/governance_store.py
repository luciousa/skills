"""One authoritative journal, extensible governed transactions and deterministic replay.

Internal governance operation receipt is versioned separately from unchanged normative
schemas. Local TTY consent is a limited assurance source, not cryptographic identity.
"""
from __future__ import annotations
from dataclasses import dataclass,field
from typing import Any,Callable
from pathlib import Path
import os,re
from ..application.project import Project
from ..domain.errors import AserfError, Invalid, Denied, Conflict, Integrity, ApprovalRequired
from ..domain.jsoncodec import loads,canonical_bytes,digest,digest_bytes,subject_digest,clone
from ..domain.governance import (ACTIONS, SYSTEM as GOV_SYSTEM, Projection, Outcome, reduce, shape_args,
    current_scope, snapshot_for, denied_path, validate_pattern, assess, evaluate)
from ..ports.state import StateReport
from ..ports.clock import Clock,SystemClock
from .state import FilesystemState,Scan,COMMITS,STAGING,MAX_RECORDS,COMMIT_NAME,_base
from .filesystem import sync_dir,no_link
from .resources import ContractRegistry

OP_SCHEMA="aserf.governance-operation/v1"
@dataclass(frozen=True)
class Consent:
    """In-process confirmation, meaningful only through an interactive local session."""
    proposal_digest:str
    confirmed:bool
@dataclass(frozen=True)
class Proposal:
    digest:str
    action:str
    request_id:str
    task_id:str|None
    expected_revision:int|None
    summary:dict
    replay:bool=False
@dataclass(frozen=True)
class GovernanceReceipt:
    transaction_id:str
    event_ref:str
    data:dict
    task_revision:int
    replayed:bool
@dataclass
class GovernedScan:
    projection:Projection=field(default_factory=Projection)
    sequence:int=0
    records:int=0
    last_commit:str|None=None
    last_event:str|None=None
    metadata:set[str]=field(default_factory=set)
    requests:dict[str,tuple[str,GovernanceReceipt,str]]=field(default_factory=dict)
    legacy_keys:set[str]=field(default_factory=set)

def intent_digest(i:dict)->str:return digest({"domain":"aserf.governance-intent/v1","intent":i})
def proposal_digest(i:dict,obs:list|dict|None)->str:
    return digest({"domain":"aserf.governance-proposal/v1","intent":i,"observed_manifest":obs})
def token_for(i:dict)->str:return intent_digest(i)[7:39]
def data_task_revision(records:list[dict])->int:
    return next(r["revision"] for r in records if r["schema"]=="aserf.task/v1")
def _operation_shape(op:dict)->None:
    if set(op)!={"schema","schema_version","project_id","record_id","intent","proposal_digest","consent_kind","observed_manifest","created_at","result","task_revision"} or op["schema"]!=OP_SCHEMA or op["schema_version"]!="1.0.0" or op["consent_kind"]!="local-session-confirmation-only":
        raise Integrity("Governance operation receipt shape is invalid.")

class GovernanceStore(FilesystemState):
    def __init__(self,project:Project,registry:ContractRegistry,clock:Clock|None=None,*,failure_hook:Callable[[str],None]|None=None):
        super().__init__(project,registry,clock,failure_hook=failure_hook)
    def commit_draft(self,*args,**kwargs):
        raise Denied("Raw draft writes are not exposed by governed state.","MODE_MUTATION_DENIED")
    def _validate_intent(self,i:dict)->None:
        if not isinstance(i,dict) or set(i)!={"action","project_id","task_id","expected_revision","request_id","correlation_id","policy_digest","args"}:
            raise Invalid("Governance intent has missing or unauthorized fields.")
        if i["action"] not in ACTIONS|{"verification.finish","fixture.finish"}:raise Invalid("Unknown governance action.")
        if i["project_id"]!=self.project.project_id:raise Denied("Intent project mismatch.","POLICY_PROJECT_MISMATCH")
        if i["policy_digest"]!=self.project.policy_digest:raise Denied("Intent policy digest mismatch.","POLICY_PROJECT_MISMATCH")
        for k in ("request_id","correlation_id"):self.registry.validate_common("record_id",i[k])
        if i["task_id"] is not None:self.registry.validate_common("uuid",i["task_id"])
        if i["expected_revision"] is not None and (type(i["expected_revision"]) is not int or i["expected_revision"]<1):raise Invalid("Expected task revision must be positive.")
        shape_args(i["action"],i["args"])
    def _observe(self,i:dict,p:Projection)->list|dict|None:
        a=i["action"];args=i["args"]
        if a!="task.create":
            t=p.task(i["task_id"])
            if i["expected_revision"]!=t["revision"]:raise Conflict("Expected task revision conflicts.")
            if t["state"] in ("COMPLETED","CANCELLED") and a not in ("memory.forget","verification.abandon"):raise Denied("Terminal task cannot be modified.","MODE_MUTATION_DENIED")
        if a in ("verification.finish","fixture.finish"):raise Denied("Synthetic receipt is internal, not caller-provided.")
        if a.startswith("fixture."):
            if a in ("fixture.revoke","fixture.reconcile"):return None
            from .fixture_execution import observe
            return observe(self,p,t)
        if a in ("review.record","finding.resolve","trace.record","completion.prepare","completion.finalize"):
            from .continuity_observation import observe_continuity
            from ..domain.delivery import delivery_ages
            return {"continuity":observe_continuity(self,p,t),"age_statuses":delivery_ages(p,t,self.clock.now())}
        if a in ("checkpoint.create","task.resume","handoff.create"):
            from .continuity_observation import observe_continuity
            return observe_continuity(self,p,t)
        from ..domain.verification import pending
        if a!="task.create" and pending(p,t["task_id"]) and a!="verification.abandon":
            raise Conflict("Unresolved invocation blocks task mutations.")
        if a in ("repo.capture","repo.diff","verification.prepare"):
            from .repository import observe_repository
            report=observe_repository(self.project,p,t)
            if a=="verification.prepare":
                from ..domain.synthetic_application import COMMAND as APP_COMMAND
                if args["command_id"]==APP_COMMAND:
                    from .application_fixture import observe_application
                    from .application_runner import application_binding
                    return {"repository":report,"binding":application_binding(),"application":observe_application(self.project,p,t)}
                from .synthetic_runner import executable_binding
                return {"repository":report,"binding":executable_binding()}
            return report
        if a=="verification.abandon":return None
        if a=="context.capture":return self.context_observation(p,t,args)
        if a in ("memory.put","memory.forget"):return None
        if a=="scope.set":
            if t["state"] not in ("DISCOVERY","PLANNING") or args["instructions_reviewed"] is not True:
                raise Denied("Scope observation requires discovery/planning and instruction-review attestation.","MODE_MUTATION_DENIED")
            if not set(args["allowed_operations"])<={"read_workspace","write_aserf_state","mutate_application","native_verification"} or ("mutate_application" in args["allowed_operations"] and t["mode"]!="IMPLEMENT"):
                raise Denied("Scope operation is not authorized.","MODE_MUTATION_DENIED")
            paths=sorted(args["allowed_paths"]);patterns=self.project.policy["denied_paths"]+args["denied_paths"]
            for pat in args["denied_paths"]:validate_pattern(pat)
            if args["classification_limit"] not in ("PUBLIC","INTERNAL"):
                raise Denied("Restricted scope cannot be observed.","DATA_CLASSIFICATION_DENIED")
        elif a=="task.transition":
            t=p.task(i["task_id"])
            edge=next((e for e in self.registry.workflows()["templates"][t["mode"]] if e["from"]==t["state"] and e["to"]==args["target_state"]),None)
            if edge is None or not set(edge["guards"])&{"G02","G03","G04","G05"}:return None
            s=current_scope(p,t);paths=s["allowed_paths"];patterns=s["denied_paths"]
        elif a in ("plan.draft","approval.grant","approval.deny","policy.record"):
            t=p.task(i["task_id"])
            if a=="policy.record" and (args["network_required"] or args["classification"] not in ("PUBLIC","INTERNAL") or args["operation"] not in ("read_workspace","mutate_application","native_verification")):return None
            if a=="policy.record" and not t["scope_ref"]:return None
            s=current_scope(p,t);paths=s["allowed_paths"];patterns=s["denied_paths"]
            if a=="policy.record" and (not set(args["paths"])<=set(paths) or any(denied_path(x,patterns) for x in args["paths"])):return None
        else:return None
        try:return self.observe_paths(paths,patterns)
        except AserfError:
            if a=="policy.record":return None
            raise
    def observe_paths(self,paths:list[str],patterns:list[str])->list:
        if len(paths)>100 or len(paths)!=len(set(paths)):raise Invalid("Exact-path snapshot exceeds limit or includes duplicates.")
        total=0;out=[]
        # Check all paths before reading any file.
        for path in paths:
            if denied_path(path,patterns):raise Denied("Scope includes denied path.","POLICY_PATH_DENIED")
        for path in sorted(paths):
            try:raw=self.guard.read(path,max_bytes=min(self.project.config["limits"]["source_max_bytes"],1048576))
            except AserfError as exc:
                if isinstance(exc,Denied):raise
                raise AserfError("SCOPE_DRIFT","Scoped file missing, changed or not readable within bounds.",5,"conflict") from exc
            total+=len(raw)
            if total>4*1024*1024:raise Invalid("Scoped snapshot byte budget exceeded.","INPUT_LIMIT")
            out.append({"path":path,"kind":"unknown","digest":digest_bytes(raw),"size_bytes":len(raw)})
        return out
    def context_observation(self,p,t,args):
        from .instructions import inspect_instructions
        from ..domain.context import ref,kind_of,memory_status
        statuses={}
        for id in args["source_refs"]:
            r=ref(p,id,t["task_id"])
            if kind_of(r)=="memory-item":statuses[id]=memory_status(p,r,self.clock.now())
        report=inspect_instructions(self.project,p,t);observed=None
        if t["scope_ref"] and not report["warnings"]:
            scope=current_scope(p,t)
            try:observed=self.observe_paths(scope["allowed_paths"],scope["denied_paths"])
            except AserfError:observed=None
        return {"instructions":report,"scope_manifest":observed,"context_max_bytes":self.project.config["limits"]["context_max_bytes"],
            "retention_days":self.project.policy["retention_days"]["context_packets"],"memory_statuses":statuses,"skill_bundle_digest":digest(self.registry.skills().hashes)}
    def _validate_manifest(self,obs):
        # Schema validation of every observation even on replay, not just creation.
        if obs is not None:
            if not isinstance(obs,list) or len(obs)>100 or any(not isinstance(v,dict) or set(v)!={"path","kind","digest","size_bytes"} or v["kind"]!="unknown" or type(v["size_bytes"]) is not int or not 0<=v["size_bytes"]<=1048576 for v in obs):
                raise Integrity("Bounded observation shape invalid.")
            for v in obs:
                self.registry.validate_common("relative_path",v["path"]);self.registry.validate_common("digest",v["digest"])
            if sorted(v["path"] for v in obs)!=[v["path"] for v in obs] or len({v["path"] for v in obs})!=len(obs) or sum(v["size_bytes"] for v in obs)>4*1024*1024:raise Integrity("Bounded observation ordering or limit invalid.")
    def _reduce(self,scan:GovernedScan,i:dict,now:str,obs)->Outcome:
        self.registry.validate_common("timestamp",now)
        if i["action"].startswith("fixture."):
            from ..domain.fixture_delivery import reduction
            prior=[{"data":r.data,"revision":r.task_revision} for _,r,_ in scan.requests.values()]
            return reduction(scan.projection,i,token=token_for(i),now=now,obs=obs,policy=self.project.policy,pd=self.project.policy_digest,root=self.guard.fingerprint,registry=self.registry,prior=prior)
        from ..domain.delivery import ACTIONS as PHASE5B, phase5b_reduce
        if i["action"] in PHASE5B:
            prior=[{"data":r.data,"revision":r.task_revision} for _,r,_ in scan.requests.values()]
            return phase5b_reduce(scan.projection,i,token=token_for(i),now=now,obs=obs,policy=self.project.policy,pd=self.project.policy_digest,root=self.guard.fingerprint,registry=self.registry,prior=prior)
        from ..domain.continuity import ACTIONS as PHASE5, phase5_reduce
        if i["action"] in PHASE5:
            return phase5_reduce(scan.projection,i,token=token_for(i),now=now,obs=obs,policy=self.project.policy,pd=self.project.policy_digest,root=self.guard.fingerprint,registry=self.registry,sequence=scan.sequence,previous=scan.last_commit,prior_receipts=[r.data for _,r,_ in scan.requests.values()])
        from ..domain.verification import ACTIONS as PHASE4, INTERNAL, pending, expected_outcome
        if i["action"] in PHASE4|{INTERNAL}:
            from ..domain.verification import phase4_reduce
            if i["action"]==INTERNAL:
                matches=[r.data for _,r,_ in scan.requests.values() if r.data.get("invocation_ref")==i["args"]["invocation_ref"] and "subject_digest" in r.data]
                if len(matches)!=1 or not isinstance(obs,dict):raise Integrity("Missing unique pending receipt.")
                prior=matches[0];a=prior["args"]
                if obs.get("pending_subject")!=prior["subject_digest"] or obs.get("plan_digest")!=prior["plan_digest"] or obs.get("snapshot_ref")!=a["baseline_ref"] or obs.get("expected_outcome")!=expected_outcome(a,prior.get("application")):
                    raise Integrity("Normalized receipt does not bind pending command.")
            return phase4_reduce(scan.projection,i,token=token_for(i),now=now,obs=obs,policy=self.project.policy,pd=self.project.policy_digest,root_fingerprint=self.guard.fingerprint,registry=self.registry)
        if i["action"]!="task.create" and pending(scan.projection,i["task_id"]):
            raise Conflict("Unresolved invocation blocks task mutations.")
        if i["action"] in ("memory.put","memory.forget","context.capture"):
            from ..domain.context import phase3_reduce
            if i["action"]=="context.capture":
                if not isinstance(obs,dict) or obs.get("context_max_bytes")!=self.project.config["limits"]["context_max_bytes"] or obs.get("retention_days")!=self.project.policy["retention_days"]["context_packets"]:raise Integrity("Context observation limits invalid.")
                self._validate_manifest(obs.get("scope_manifest"))
            return phase3_reduce(scan.projection,i,token=token_for(i),now=now,obs=obs,policy=self.project.policy,registry=self.registry)
        self._validate_manifest(obs)
        return reduce(scan.projection,i,token=token_for(i),now=now,obs=obs,policy=self.project.policy,pd=self.project.policy_digest,root_fingerprint=self.guard.fingerprint,registry=self.registry)
    def _scan(self,max_records:int=MAX_RECORDS,**kwargs)->GovernedScan:
        if type(max_records) is not int or not 0<=max_records<=MAX_RECORDS:raise Invalid("Invalid state scan limit.","INPUT_LIMIT")
        self.project.revalidate(self.registry)
        dirs=self._names(COMMITS,max_records+1)
        prefix=[]
        for d in dirs:
            if not COMMIT_NAME.fullmatch(d):raise Integrity("Invalid commit directory name.")
            files=set(self._names(COMMITS+"/"+d,25))
            if "draft.json" in files:prefix.append(d)
            else:break
        # Read old inert Phase 1 prefix exactly as implemented originally; no destructive migration.
        old=super()._scan(max_records,_legacy_prefix=prefix)
        scan=GovernedScan(sequence=old.sequence,records=old.records,last_commit=old.last_commit,last_event=old.last_event,
                          metadata=set(old.metadata_ids),legacy_keys=set(old.request_index))
        for t in old.latest.values():
            scan.projection.records[t["record_id"]]=clone(t);scan.projection.tasks[t["task_id"]]=clone(t);scan.projection.order[t["record_id"]]=0
        for directory in dirs[len(prefix):]:
            m=COMMIT_NAME.fullmatch(directory)
            if not m or int(m.group(1))!=scan.sequence+1:raise Integrity("Discontinuous commit chain.")
            seq=int(m.group(1));tok=m.group(2);root=COMMITS+"/"+directory;txid="tx-"+tok
            _,tx=self._read(root+"/manifest.json");self.registry.validate("transaction",tx)
            if (tx["project_id"]!=self.project.project_id or tx["record_id"]!=txid or tx["revision"]!=1 or tx["actor"]!=GOV_SYSTEM or tx["event_sequence"]!=seq or tx["previous_commit_digest"]!=scan.last_commit or tx["commit_digest"]!=subject_digest(tx,"commit_digest")):
                raise Integrity("Governance manifest binding invalid.")
            entries=tx["record_entries"];n=len(entries)-3
            if not 1<=n<=10:raise Integrity("Governance transaction record count invalid.")
            filenames=["operation.json"]+[f"record-{x:02d}.json" for x in range(n)]+["event.json","idempotency.json"]
            if [e["path"] for e in entries]!=filenames or set(self._names(root,25))!=set(filenames)|{"manifest.json"}:
                raise Integrity("Governance transaction missing, reordered or unexpected files.")
            if scan.records+len(entries)>max_records:raise Invalid("State scan bound cannot cover committed records.","INPUT_LIMIT")
            values=[]
            for entry in entries:
                raw,v=self._read(root+"/"+entry["path"])
                if len(raw)!=entry["size_bytes"] or digest_bytes(raw)!=entry["digest"] or v.get("record_id")!=entry["ref"] or v.get("project_id")!=self.project.project_id:raise Integrity("Governance entry integrity invalid.")
                values.append(v)
            op=values[0];records=values[1:-2];ev=values[-2];idem=values[-1]
            _operation_shape(op)
            i=op["intent"];self._validate_intent(i)
            if tok!=token_for(i) or op["record_id"]!="op-"+tok or op["created_at"]!=tx["created_at"] or op["proposal_digest"]!=proposal_digest(i,op["observed_manifest"]) or tx["payload_digest"]!=intent_digest(i) or tx["idempotency_key"]!=i["request_id"] or tx["expected_task_revision"]!=i["expected_revision"]:
                raise Integrity("Governance intent or confirmation digest mismatch.")
            if i["request_id"] in scan.legacy_keys or i["request_id"] in scan.requests:raise Integrity("Duplicate idempotency identity.")
            # Deterministically regenerate permitted records and result from previous committed state.
            out=self._reduce(scan,i,op["created_at"],op["observed_manifest"])
            if out.records!=records or op["result"]!=out.data or op["task_revision"]!=data_task_revision(records):
                raise Integrity("Persisted governance result differs from semantic replay.")
            self.registry.validate("event",ev);self.registry.validate("idempotency",idem)
            exp_ev={**_base("event",self.project.project_id,"ev-"+tok,op["created_at"]),"actor":GOV_SYSTEM.copy(),
                "sequence":seq,"event_type":"governance."+i["action"],"correlation_id":i["correlation_id"],
                "entity_ref":out.primary_ref,"previous_digest":scan.last_event,"payload_ref":op["record_id"],"reason_codes":out.reasons}
            exp_ev["digest"]=subject_digest(exp_ev,"digest")
            exp_idem={**_base("idempotency",self.project.project_id,"idem-"+tok,op["created_at"]),"actor":GOV_SYSTEM.copy(),
                "request_id":i["request_id"],"payload_digest":intent_digest(i),"transaction_ref":txid,"result_ref":out.primary_ref}
            if ev!=exp_ev or idem!=exp_idem:raise Integrity("Governance audit or idempotency replay mismatch.")
            meta={txid,op["record_id"],ev["record_id"],idem["record_id"]}
            if len(meta)!=4 or meta&scan.metadata or meta&set(scan.projection.records) or meta&{r["record_id"] for r in records} or scan.metadata&{r["record_id"] for r in records}:
                raise Integrity("Governance metadata identity collision.")
            scan.projection.apply(records,seq,op["intent"])
            scan.metadata.update(meta);scan.sequence=seq;scan.last_commit=tx["commit_digest"];scan.last_event=ev["digest"];scan.records+=len(entries)
            receipt=GovernanceReceipt(txid,ev["record_id"],clone(out.data),op["task_revision"],False)
            scan.requests[i["request_id"]]=(intent_digest(i),receipt,op["proposal_digest"])
        return scan
    def _receipt(self,scan:GovernedScan,i:dict)->tuple[GovernanceReceipt,str]|None:
        key=i["request_id"]
        if key in scan.legacy_keys:raise Conflict("Request identity belongs to a Phase 1 commit.")
        if key not in scan.requests:return None
        old,receipt,proposal=scan.requests[key]
        if old!=intent_digest(i):raise Conflict("Idempotency key used with different intent.")
        return GovernanceReceipt(receipt.transaction_id,receipt.event_ref,clone(receipt.data),receipt.task_revision,True),proposal
    def view(self)->Projection:
        try:return self._scan().projection
        except AserfError as exc:raise Integrity("Governed journal could not be verified.") from exc
    def check(self,max_records:int=MAX_RECORDS)->StateReport:
        try:
            scan=self._scan(max_records);staged,locked=self._pending();limitations=[]
            if staged:limitations.append("Uncommitted staging or recovery intent requires review; no automatic cleanup.")
            if locked:limitations.append("Writer lock or recovery guard exists; no automatic lock stealing.")
            from ..domain.verification import pending
            if pending(scan.projection):limitations.append("Unresolved invocation; result uncertain, no automatic retry. Inspect and explicitly abandon only when reconciled.")
            return StateReport(not(staged or locked),scan.sequence,scan.records,staged,locked,(),tuple(limitations))
        except AserfError as exc:
            return StateReport(False,None,None,None,None,(),("Committed state or scan boundary could not be validated.",exc.code+": "+exc.message))
        except OSError:return StateReport(False,None,None,None,None,(),("Local state could not be inspected.",))
    def read_latest_draft(self,task_id:str)->dict|None:
        return clone(self.view().tasks.get(task_id))
    def preview(self,intent:dict)->Proposal:
        i=clone(intent);self._validate_intent(i)
        try:scan=self._scan()
        except AserfError as exc:raise Integrity("Cannot preview unverifiable state.") from exc
        replay=self._receipt(scan,i)
        if replay:
            receipt,proposal=replay
            return Proposal(proposal,i["action"],i["request_id"],i["task_id"],i["expected_revision"],{"prior_result":receipt.data,"task_revision":receipt.task_revision},True)
        pending,lock=self._pending()
        if pending or lock:raise Conflict("Unresolved staging or writer lock blocks governance proposal.","LOCK_CONFLICT")
        obs=self._observe(i,scan.projection);out=self._reduce(scan,i,self.clock.now(),obs)
        summary={"result_preview":out.data,"new_task_revision":data_task_revision(out.records),"args":i["args"],"authority":"local-session-only"}
        if i["action"] in ("approval.grant","approval.deny"):
            t=scan.projection.task(i["task_id"]);plan=scan.projection.ref(t["plan_ref"],t["task_id"],"plan")
            s=current_scope(scan.projection,t)
            summary.update({"scope":s,"plan":plan,"requirements":scan.projection.family(t["task_id"],"requirement")})
        return Proposal(proposal_digest(i,obs),i["action"],i["request_id"],i["task_id"],i["expected_revision"],summary)
    def commit(self,intent:dict,consent:Consent)->GovernanceReceipt:
        i=clone(intent);self._validate_intent(i)
        if consent.confirmed is not True:raise ApprovalRequired("Exact local-session proposal confirmation required.")
        if i["action"] in ("verification.finish","fixture.finish"):raise Denied("Internal effect receipts cannot be supplied by a caller.")
        with self._lock():return self._commit_locked(i,consent)
    def _commit_locked(self,i,consent,*,internal=False,observed=None):
        try:scan=self._scan()
        except AserfError as exc:raise Integrity("Cannot write unverifiable governance state.") from exc
        replay=self._receipt(scan,i)
        if replay:
            receipt,pd=replay
            if consent.proposal_digest!=pd:raise ApprovalRequired("Committed intent confirmation digest differs.")
            return receipt
        pending,_=self._pending()
        if pending:raise Conflict("Unresolved stage blocks new governance commit.","LOCK_CONFLICT")
        obs=observed if internal else self._observe(i,scan.projection);pd=proposal_digest(i,obs)
        if pd!=consent.proposal_digest:raise Conflict("Confirmed proposal changed before commit.")
        now=self.clock.now();out=self._reduce(scan,i,now,obs);tok=token_for(i);seq=scan.sequence+1;txid="tx-"+tok
        op={"schema":OP_SCHEMA,"schema_version":"1.0.0","project_id":self.project.project_id,"record_id":"op-"+tok,
            "intent":i,"proposal_digest":pd,"consent_kind":"local-session-confirmation-only","observed_manifest":obs,
            "created_at":now,"result":out.data,"task_revision":data_task_revision(out.records)}
        event={**_base("event",self.project.project_id,"ev-"+tok,now),"actor":GOV_SYSTEM.copy(),"sequence":seq,
               "event_type":"governance."+i["action"],"correlation_id":i["correlation_id"],"entity_ref":out.primary_ref,
               "previous_digest":scan.last_event,"payload_ref":op["record_id"],"reason_codes":out.reasons}
        event["digest"]=subject_digest(event,"digest")
        idem={**_base("idempotency",self.project.project_id,"idem-"+tok,now),"actor":GOV_SYSTEM.copy(),
              "request_id":i["request_id"],"payload_digest":intent_digest(i),"transaction_ref":txid,"result_ref":out.primary_ref}
        self.registry.validate("event",event);self.registry.validate("idempotency",idem)
        vals=[op,*out.records,event,idem];names=["operation.json"]+[f"record-{x:02d}.json" for x in range(len(out.records))]+["event.json","idempotency.json"]
        meta={txid,op["record_id"],event["record_id"],idem["record_id"]}
        if meta&scan.metadata or meta&set(scan.projection.records) or meta&{r["record_id"] for r in out.records} or scan.metadata&{r["record_id"] for r in out.records}:raise Conflict("Governance metadata identity collision.")
        # Validate revision/reference relationships before publication.
        scan.projection.apply(out.records,seq,i)
        if scan.records+len(vals)>MAX_RECORDS:raise Invalid("State record limit reached.","INPUT_LIMIT")
        raw=[canonical_bytes(v) for v in vals]
        tx={**_base("transaction",self.project.project_id,txid,now),"actor":GOV_SYSTEM.copy(),
            "expected_task_revision":i["expected_revision"],"idempotency_key":i["request_id"],"payload_digest":intent_digest(i),
            "record_entries":[{"ref":v["record_id"],"path":n,"digest":digest_bytes(b),"size_bytes":len(b)} for v,n,b in zip(vals,names,raw)],
            "previous_commit_digest":scan.last_commit,"event_sequence":seq}
        tx["commit_digest"]=subject_digest(tx,"commit_digest");self.registry.validate("transaction",tx)
        stage=STAGING+"/"+tok;final=COMMITS+f"/{seq:08d}-{tok}"
        self.guard.mkdir_new(stage);self._hit("after_stage")
        for n,b in zip(names,raw):self.guard.write_new(stage+"/"+n,b)
        self._hit("after_records");self.guard.write_new(stage+"/manifest.json",canonical_bytes(tx))
        sync_dir(self.guard.target(stage));sync_dir(self.guard.target(STAGING));self._hit("before_publish")
        self.project.revalidate(self.registry)
        # Re-observe relevant file paths as close as practical to publication.
        # No universal TOCTOU protection against external writers is claimed.
        # Rebuild current projection without uncommitted records for the check.
        live=self._scan()
        if not internal and self._observe(i,live.projection)!=obs:raise Conflict("Observed baseline changed before publication; stage retained.")
        dest=self.guard.target(final,must_exist=False)
        if os.path.lexists(dest):raise Conflict("Commit destination exists.")
        try:os.rename(self.guard.target(stage),dest)
        except OSError as exc:raise Integrity("Governance publication may be incomplete.") from exc
        sync_dir(self.guard.target(COMMITS));sync_dir(self.guard.target(STAGING));self._hit("after_publish")
        return GovernanceReceipt(txid,event["record_id"],clone(out.data),op["task_revision"],False)


    def execute_prepared(self, intent, receipt):
        """Only a fresh, explicitly confirmed in-session pending receipt may launch.
        Lock held through immediate recheck, execution and result publication.
        Any process death leaves pending/lock; never automatically rerun.
        """
        from ..domain.verification import command_gate, pending, outcome_valid, expected_outcome, APP_COMMAND
        from .repository import observe_repository
        from .synthetic_runner import executable_binding,execute_fixed,normalized
        if intent["action"]!="verification.prepare" or receipt.replayed:
            raise Denied("Replayed or non-pending requests cannot launch.")
        with self._lock():
            scan=self._scan();stored=self._receipt(scan,intent)
            if not stored or stored[0].data!=receipt.data or stored[0].transaction_id!=receipt.transaction_id:
                raise Integrity("Pending invocation receipt mismatch.")
            p=scan.projection;t=p.task(intent["task_id"]);v=receipt.data
            inv=p.ref(v["invocation_ref"],t["task_id"],"invocation")
            if inv["status"]!="pending" or t["revision"]!=receipt.task_revision or len(pending(p))!=1:
                raise Conflict("Invocation already reconciled or task changed.")
            if self._pending()[0]:raise Conflict("Unresolved staging blocks execution.")
            now=self.clock.now();started=now;args=v["args"];expected=expected_outcome(args,v.get("application"))
            is_app=args["command_id"]==APP_COMMAND
            if is_app:
                from .application_fixture import observe_application
                from .application_runner import application_binding, execute_application
            def current_binding():return application_binding() if is_app else executable_binding()
            def observation(repo,binding):
                o={"repository":repo,"binding":binding}
                if is_app:
                    app=observe_application(self.project,p,t)
                    if app!=v.get("application"):raise Conflict("Closed application observation drift.","SCOPE_DRIFT")
                    o["application"]=app
                return o
            try:
                repo=observe_repository(self.project,p,t)
                if digest(repo)!=v["repository_digest"]:raise Conflict("Repository drift.","SCOPE_DRIFT")
                binding=current_binding()
                if binding!=v["binding"]:raise Conflict("Executable binding changed.")
                command_gate(p,t,self.project.policy,self.project.policy_digest,args,observation(repo,binding),now,self.guard.fingerprint)
            except AserfError:
                result=normalized("conflict",reason="SCOPE_DRIFT")
            else:
                result=execute_application(v["application"]["variant"],args["timeout_seconds"],binding) if is_app else execute_fixed(args["args"],args["timeout_seconds"],binding)
                # Even a successful process cannot certify freshness if later observation changed.
                try:
                    fresh=observe_repository(self.project,p,t)
                    if digest(fresh)!=v["repository_digest"]:raise Conflict("Repository drift.")
                    command_gate(p,t,self.project.policy,self.project.policy_digest,args,observation(fresh,binding),self.clock.now(),self.guard.fingerprint)
                except AserfError:
                    result=normalized("conflict",reason="SCOPE_DRIFT")
            outcome_valid(result,expected);ended=self.clock.now()
            finish={**intent,"action":"verification.finish","request_id":"finish-"+token_for(intent),"correlation_id":intent["correlation_id"],"expected_revision":t["revision"],"args":{"invocation_ref":inv["record_id"]}}
            obs={"result":result,"started_at":started,"ended_at":ended,"pending_subject":inv["input_digest"],"plan_digest":v["plan_digest"],"snapshot_ref":args["baseline_ref"],"expected_outcome":expected}
            self._validate_intent(finish)
            return self._commit_locked(finish,Consent(proposal_digest(finish,obs),True),internal=True,observed=obs)
