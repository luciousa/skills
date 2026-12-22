"""Foundation-only filesystem transactions. No task workflow or authorization writer."""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime
from typing import Any, Callable, Iterator
from uuid import uuid4
import os
import re
from ..application.project import Project, RUNTIME
from ..domain.errors import AserfError, Invalid, Denied, Conflict, Integrity
from ..domain.jsoncodec import canonical_bytes, loads, digest, digest_bytes, subject_digest, clone
from ..ports.clock import Clock, SystemClock
from ..ports.state import StateReport, CommitReceipt
from .filesystem import no_link, sync_dir
from .resources import ContractRegistry

COMMITS=RUNTIME+"/commits"
STAGING=RUNTIME+"/staging"
LOCK=RUNTIME+"/write.lock"
MAX_RECORDS=10000
NAMES=("draft.json","event.json","idempotency.json")
COMMIT_NAME=re.compile(r"^([0-9]{8})-([0-9a-f]{32})$")
SYSTEM={"kind":"system","ref":"aserf-foundation"}

def _base(schema: str, project: str, rid: str, now: str) -> dict[str,Any]:
    return {"schema":f"aserf.{schema}/v1","schema_version":"1.0.0","project_id":project,
            "record_id":rid,"revision":1,"created_at":now,"actor":SYSTEM.copy()}

def _payload(draft: dict[str,Any], expected: int|None, correlation: str) -> str:
    return digest({"domain":"aserf.foundation-draft-commit/v1","draft":draft,
                   "expected_task_revision":expected,"correlation_id":correlation})

@dataclass
class Scan:
    sequence: int=0
    last_commit: str|None=None
    last_event: str|None=None
    records: int=0
    latest: dict[str,dict[str,Any]]=field(default_factory=dict)
    ids: dict[str,str]=field(default_factory=dict)
    request_index: dict[str,tuple[str,CommitReceipt]]=field(default_factory=dict)
    metadata_ids: set[str]=field(default_factory=set)

class FilesystemState:
    """Internal port for a single inert task draft plus generated audit/idempotency.

    The CLI does not expose this mutation primitive; Phase 2 must integrate policy
    and approval before workflow writes. It rejects authority and state promotion.
    """
    def __init__(self, project: Project, registry: ContractRegistry, clock: Clock|None=None,
                 *, failure_hook: Callable[[str],None]|None=None):
        self.project=project;self.registry=registry;self.clock=clock or SystemClock()
        self.guard=project.guard
        self._failure_hook=failure_hook  # test-only failure injection
    def _hit(self, point: str) -> None:
        if self._failure_hook is not None:self._failure_hook(point)
    def _read(self, rel: str) -> tuple[bytes,dict[str,Any]]:
        raw=self.guard.read(rel,max_bytes=4*1024*1024)
        val=loads(raw)
        if not isinstance(val,dict) or raw!=canonical_bytes(val):
            raise Integrity("Stored record is not canonical JSON.")
        return raw,val
    def _names(self, rel: str, max_items: int) -> list[str]:
        p=self.guard.target(rel);no_link(p,directory=True)
        out=[]
        try:
            with os.scandir(p) as it:
                for entry in it:
                    if len(out)>=max_items: raise Invalid("State scan exceeds the configured bound.","INPUT_LIMIT")
                    out.append(entry.name)
        except OSError as exc: raise Integrity("Unable to enumerate approved local state.") from exc
        return sorted(out)
    def _validate_draft(self, draft: dict[str,Any]) -> None:
        self.registry.validate("task",draft)
        if draft["project_id"]!=self.project.project_id:
            raise Denied("Cross-project record rejected.","POLICY_PROJECT_MISMATCH")
        if (draft["state"]!="CREATED" or draft["mode"] not in ("DISCOVER","PLAN_ONLY")
            or draft["risk"] not in ("R0","R1") or draft["scope_ref"] is not None or draft["plan_ref"] is not None):
            raise Denied("Phase 1 stores inert planning drafts only.","MODE_MUTATION_DENIED")
        if datetime.fromisoformat(draft["updated_at"].replace("Z","+00:00"))<datetime.fromisoformat(draft["created_at"].replace("Z","+00:00")):
            raise Invalid("Draft update timestamp precedes its creation.")
        # No approval is inferred from actor fields.
        if draft["actor"]["kind"] not in ("system","human-local","assistant","unknown") or draft["actor"].get("authority_ref") is not None:
            raise Denied("Authority-bearing draft records are not accepted in Phase 1.","MODE_MUTATION_DENIED")
    def _revision(self, scan: Scan, draft: dict[str,Any], expected: int|None) -> None:
        latest=scan.latest.get(draft["task_id"])
        if latest is None:
            if expected is not None or draft["revision"]!=1 or draft["record_id"] in scan.ids or draft["record_id"] in scan.metadata_ids:
                raise Conflict("Initial draft identity or revision conflicts.")
        elif (expected!=latest["revision"] or draft["revision"]!=latest["revision"]+1
              or draft["record_id"]!=latest["record_id"] or draft["created_at"]!=latest["created_at"]
              or datetime.fromisoformat(draft["updated_at"].replace("Z","+00:00"))<datetime.fromisoformat(latest["updated_at"].replace("Z","+00:00"))):
            raise Conflict("Draft revision is stale or identity changed.")
    def _scan(self, max_records: int=MAX_RECORDS, *, _legacy_prefix: list[str]|None=None) -> Scan:
        if not isinstance(max_records,int) or isinstance(max_records,bool) or not 0<=max_records<=MAX_RECORDS:
            raise Invalid("Invalid state scan limit.","INPUT_LIMIT")
        self.project.revalidate(self.registry)
        scan=Scan()
        # 3 record entries per committed transaction; marker is separately verified.
        names=self._names(COMMITS,max_records//3+1) if _legacy_prefix is None else _legacy_prefix
        for directory in names:
            if scan.records+3>max_records: raise Invalid("State scan bound cannot cover committed records.","INPUT_LIMIT")
            m=COMMIT_NAME.fullmatch(directory)
            if m is None or int(m.group(1))!=scan.sequence+1: raise Integrity("Invalid or discontinuous commit sequence.")
            seq=int(m.group(1));tx_id="tx-"+m.group(2);prefix=COMMITS+"/"+directory
            if set(self._names(prefix,5))!={"manifest.json",*NAMES}:
                raise Integrity("Committed transaction contains missing or unexpected files.")
            _,tx=self._read(prefix+"/manifest.json")
            self.registry.validate("transaction",tx)
            if (tx["project_id"]!=self.project.project_id or tx["record_id"]!=tx_id or tx["revision"]!=1 or
                tx["actor"]!=SYSTEM or tx["previous_commit_digest"]!=scan.last_commit or
                tx["event_sequence"]!=seq or tx["commit_digest"]!=subject_digest(tx,"commit_digest")
                or tx_id in scan.metadata_ids or tx_id in scan.ids):
                raise Integrity("Transaction identity, project, sequence or digest is invalid.")
            entries=tx["record_entries"]
            if len(entries)!=3 or [e["path"] for e in entries]!=list(NAMES):
                raise Integrity("Transaction record manifest has an invalid shape.")
            values={}
            for item in entries:
                raw,record=self._read(prefix+"/"+item["path"])
                if (len(raw)!=item["size_bytes"] or digest_bytes(raw)!=item["digest"] or
                    record.get("record_id")!=item["ref"] or record.get("project_id")!=self.project.project_id):
                    raise Integrity("Manifest record hash, reference or project mismatch.")
                values[item["path"]]=record
            draft=values["draft.json"];ev=values["event.json"];idem=values["idempotency.json"]
            self._validate_draft(draft);self.registry.validate("event",ev);self.registry.validate("idempotency",idem)
            self._revision(scan,draft,tx["expected_task_revision"])
            required_event=(ev["sequence"]==seq and ev["previous_digest"]==scan.last_event
                            and ev["digest"]==subject_digest(ev,"digest") and ev["actor"]==SYSTEM
                            and ev["event_type"]=="foundation.draft.commit" and ev["revision"]==1
                            and ev["entity_ref"]==draft["record_id"] and ev["payload_ref"]==draft["record_id"]
                            and ev["record_id"]=="ev-"+m.group(2) and ev["reason_codes"]==[])
            pd=_payload(draft,tx["expected_task_revision"],ev["correlation_id"])
            required_idem=(idem["revision"]==1 and idem["actor"]==SYSTEM and idem["record_id"]=="idem-"+m.group(2)
                           and idem["request_id"]==tx["idempotency_key"] and idem["payload_digest"]==tx["payload_digest"]==pd
                           and idem["transaction_ref"]==tx_id and idem["result_ref"]==draft["record_id"]
                           and idem["request_id"] not in scan.request_index)
            if ev["created_at"]!=tx["created_at"] or idem["created_at"]!=tx["created_at"]:
                raise Integrity("Transaction audit timestamps disagree.")
            metadata={tx_id,ev["record_id"],idem["record_id"]}
            if (not required_event or not required_idem or len(metadata)!=3 or draft["record_id"] in metadata
                or metadata & scan.metadata_ids or metadata & set(scan.ids)):
                raise Integrity("Event, idempotency or record reference integrity failed.")
            receipt=CommitReceipt(tx_id,seq,tx["commit_digest"],draft["record_id"],False)
            scan.request_index[idem["request_id"]]=(pd,receipt)
            scan.latest[draft["task_id"]]=draft
            scan.ids[draft["record_id"]]=draft["task_id"];scan.metadata_ids.update(metadata)
            scan.sequence=seq;scan.last_commit=tx["commit_digest"];scan.last_event=ev["digest"];scan.records+=3
        return scan
    @contextmanager
    def _lock(self) -> Iterator[None]:
        token=uuid4().hex
        from .recovery import lock_body,recovery_guard_present
        body=lock_body(self.project.project_id,self.clock.now(),token)
        self.project.revalidate(self.registry)
        if recovery_guard_present(self):raise Conflict("Recovery guard present; writer denied.","LOCK_CONFLICT")
        try:self.guard.write_new(LOCK,canonical_bytes(body))
        except Conflict as exc:raise Conflict("Project writer lock present; no automatic lock stealing.","LOCK_CONFLICT") from exc
        try:
            sync_dir(self.guard.target(RUNTIME))
            if recovery_guard_present(self):raise Conflict("Recovery guard appeared; writer denied.","LOCK_CONFLICT")
            yield
        finally:
            # Only release the exact lock we acquired. Real killed process leaves it.
            try:
                raw=self.guard.read(LOCK,max_bytes=4096)
                if loads(raw)!=body:raise Integrity("Writer lock ownership changed; not removed.")
                self.guard.target(LOCK).unlink()
                sync_dir(self.guard.target(RUNTIME))
            except OSError as exc:raise Integrity("Unable to release owned writer lock.") from exc
    def _pending(self) -> tuple[int,bool]:
        count=0
        for stage in self._names(STAGING,MAX_RECORDS):
            # Nothing inside a staging tree is interpreted as committed state.
            if not re.fullmatch(r"[0-9a-f]{32}",stage): raise Integrity("Unexpected staging boundary entry.")
            no_link(self.guard.target(STAGING+"/"+stage),directory=True);count+=1
        lp=self.guard.target(LOCK,must_exist=False)
        locked=os.path.lexists(lp)
        if locked:no_link(lp,directory=False)
        from .recovery import unresolved_recoveries,recovery_guard_present
        from .active_restore import unresolved as unresolved_repairs
        return count+len(unresolved_recoveries(self))+unresolved_repairs(self),locked or recovery_guard_present(self)
    def check(self,max_records: int=MAX_RECORDS) -> StateReport:
        try:
            scan=self._scan(max_records);pending,locked=self._pending()
            limitations=[]
            if pending:limitations.append("Uncommitted staging requires review; no automatic cleanup.")
            if locked:limitations.append("Writer lock exists; no automatic recovery or lock stealing.")
            return StateReport(not (pending or locked),scan.sequence,scan.records,pending,locked,(),tuple(limitations))
        except AserfError as exc:
            return StateReport(False,None,None,None,None,(),("Committed state or scan boundary could not be validated.",exc.code+": "+exc.message))
        except OSError:
            return StateReport(False,None,None,None,None,(),("Local state could not be inspected.",))
    def read_latest_draft(self, task_id: str) -> dict[str,Any]|None:
        self.registry.validate_common("uuid",task_id)
        # Committed state readable independently of pending staging; no uncommitted state.
        try:result=self._scan().latest.get(task_id)
        except AserfError as exc:raise Integrity("Committed draft state could not be verified.") from exc
        return clone(result) if result is not None else None
    def commit_draft(self, draft: dict[str,Any], *, request_id: str, expected_revision: int|None,
                     correlation_id: str) -> CommitReceipt:
        self.registry.validate_common("record_id",request_id)
        self.registry.validate_common("record_id",correlation_id)
        if expected_revision is not None and (not isinstance(expected_revision,int) or isinstance(expected_revision,bool) or expected_revision<1):
            raise Invalid("Expected revision must be null or a positive integer.")
        draft=clone(draft);self._validate_draft(draft)
        pd=_payload(draft,expected_revision,correlation_id)
        with self._lock():
            try:scan=self._scan()
            except AserfError as exc:raise Integrity("Cannot write when committed state is not verified.") from exc
            # Safe idempotency replay first, even if the expected revision is now historical.
            if request_id in scan.request_index:
                old_digest,old=scan.request_index[request_id]
                if old_digest!=pd:raise Conflict("Idempotency key already used with different content.")
                return CommitReceipt(old.transaction_id,old.sequence,old.commit_digest,old.record_ref,True)
            pending,_=self._pending()
            if pending:raise Conflict("Uncommitted staging requires explicit recovery review.","LOCK_CONFLICT")
            self._revision(scan,draft,expected_revision)
            if scan.records+3>MAX_RECORDS:raise Invalid("State record limit reached.","INPUT_LIMIT")
            sequence=scan.sequence+1;token=uuid4().hex;txid="tx-"+token
            now=self.clock.now()
            event={**_base("event",self.project.project_id,"ev-"+token,now),"sequence":sequence,
                 "event_type":"foundation.draft.commit","correlation_id":correlation_id,
                 "entity_ref":draft["record_id"],"previous_digest":scan.last_event,
                 "payload_ref":draft["record_id"],"reason_codes":[]}
            event["digest"]=subject_digest(event,"digest")
            idem={**_base("idempotency",self.project.project_id,"idem-"+token,now),"request_id":request_id,
                 "payload_digest":pd,"transaction_ref":txid,"result_ref":draft["record_id"]}
            self.registry.validate("event",event);self.registry.validate("idempotency",idem)
            values=[draft,event,idem];raws=[canonical_bytes(v) for v in values]
            tx={**_base("transaction",self.project.project_id,txid,now),"expected_task_revision":expected_revision,
                "idempotency_key":request_id,"payload_digest":pd,"record_entries":[
                 {"ref":v["record_id"],"path":n,"digest":digest_bytes(b),"size_bytes":len(b)}
                 for n,v,b in zip(NAMES,values,raws)],
                "previous_commit_digest":scan.last_commit,"event_sequence":sequence}
            tx["commit_digest"]=subject_digest(tx,"commit_digest")
            self.registry.validate("transaction",tx)
            stage=STAGING+"/"+token;final=COMMITS+f"/{sequence:08d}-{token}"
            self.guard.mkdir_new(stage)
            self._hit("after_stage")
            for name,data in zip(NAMES,raws):self.guard.write_new(stage+"/"+name,data)
            self._hit("after_records")
            self.guard.write_new(stage+"/manifest.json",canonical_bytes(tx))
            sync_dir(self.guard.target(stage));sync_dir(self.guard.target(STAGING))
            self._hit("before_publish")
            self.project.revalidate(self.registry)
            dest=self.guard.target(final,must_exist=False)
            if os.path.lexists(dest):raise Conflict("Commit destination already exists.")
            # Same local filesystem, serialized cooperating writers. Marker is directory publication.
            try:os.rename(self.guard.target(stage),dest)
            except OSError as exc:raise Integrity("Transaction publication failed or is uncertain.") from exc
            sync_dir(self.guard.target(COMMITS));sync_dir(self.guard.target(STAGING))
            self._hit("after_publish")
            return CommitReceipt(txid,sequence,tx["commit_digest"],draft["record_id"],False)
