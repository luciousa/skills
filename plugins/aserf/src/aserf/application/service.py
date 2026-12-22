"""Local bootstrap and read-only governance catalog dispatcher."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from uuid import uuid4
import sys
from ..domain.errors import AserfError, Invalid, Denied, Integrity, Unavailable, ApprovalRequired
from ..domain.jsoncodec import digest
from ..domain.models import JsonRecord, ToolResult
from ..infrastructure.resources import ContractRegistry
from ..infrastructure.filesystem import canonical_root
from ..infrastructure.governance_store import GovernanceStore
from ..domain.governance import assess, evaluate, current_scope, denied_path
from .project import Project, ProjectInitializer, LocalInitConsent, CONFIG, POLICY

from .verification_service import READ_REPO
from .continuity_service import READ_CONTINUITY
from .delivery_service import READ_DELIVERY

READ_CONTEXT=frozenset(("skill.list","skill.resolve","context.build","memory.query"))
SUPPORTED=frozenset(("doctor","project.init","project.inspect","config.validate","state.check","task.get","risk.assess","policy.evaluate"))|READ_CONTEXT|READ_REPO|READ_CONTINUITY|READ_DELIVERY
READ_GOVERNANCE=frozenset(("task.get","risk.assess","policy.evaluate"))
def envelope(tool: str, args: dict[str,Any], *, project_id: str|None=None,
             policy_digest: str|None=None, dry_run: bool=True) -> dict[str,Any]:
    rid="req-"+uuid4().hex
    return {"schema":"aserf.tool-request/v1","schema_version":"1.0.0","tool_id":tool,
            "request_id":rid,"correlation_id":rid,"project_id":project_id,"task_id":None,
            "expected_task_revision":None,"policy_digest":policy_digest,
            "actor":{"kind":"unknown","ref":"local-cli"},"approval_refs":[],"args":args,"dry_run":dry_run}

def _safe_id(value: Any,default: str) -> str:
    import re
    return value if isinstance(value,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",value) else default
def make_result(request: dict[str,Any]|None, *, data: dict[str,Any]|None=None,
                warnings: list[str]|None=None, message: str="", error: AserfError|None=None, audit_event_ref: str|None=None) -> ToolResult:
    req=request if isinstance(request,dict) else {}
    rid="req-"+uuid4().hex
    result={"schema":"aserf.tool-result/v1","schema_version":"1.0.0",
            "tool_id":_safe_id(req.get("tool_id"),"cli.invalid"),"request_id":_safe_id(req.get("request_id"),rid),
            "correlation_id":_safe_id(req.get("correlation_id"),rid),"status":error.status if error else "success",
            "data":data or {},"warnings":warnings or [],"evidence_ids":[],
            "error_code":error.code if error else None,"audit_event_ref":audit_event_ref,
            "message":error.message if error else message}
    return ToolResult(JsonRecord.create(result),error.exit_code if error else 0)

class Service:
    def __init__(self,registry: ContractRegistry|None=None):
        self.registry=registry or ContractRegistry()
    def _bound_root(self, bound: str|Path|None, supplied: str|None=None) -> Path:
        if bound is None:raise Invalid("An explicit approved root is required.")
        root=canonical_root(bound)
        if supplied is not None and canonical_root(supplied)!=root:
            raise Denied("Request root does not match the caller-bound project.","POLICY_PROJECT_MISMATCH")
        return root
    def _verify_context(self, request: dict[str,Any], p: Project) -> None:
        if request["project_id"] is not None and request["project_id"]!=p.project_id:
            raise Denied("Request targets a different project.","POLICY_PROJECT_MISMATCH")
        if request["policy_digest"] is not None and request["policy_digest"]!=p.policy_digest:
            raise Denied("Request policy digest is not current.","POLICY_PROJECT_MISMATCH")
    def dispatch(self, request: dict[str,Any], *, root: str|Path|None=None,
                 local_init_consent: LocalInitConsent|None=None) -> ToolResult:
        """No arbitrary host action. Raw envelope callers can only preview initialization."""
        try:
            self.registry.validate_request(request)
            tool=request["tool_id"];args=request["args"]
            if tool not in SUPPORTED:raise Unavailable("Requested catalog operation is not exposed by raw request; use explicit local governance command where available.")
            if tool in READ_DELIVERY:
                if request["approval_refs"] or request["expected_task_revision"] is not None:raise Invalid("Delivery evidence query is read-only.")
                from .delivery_service import read_catalog
                project=Project.open(self._bound_root(root),self.registry);self._verify_context(request,project)
                data,warnings=read_catalog(tool,args,project,self.registry,request["task_id"])
                result=make_result(request,data=data,warnings=warnings,message="Read-only evidence freshness assessment completed.")
                self.registry.validate_result(result.as_dict());return result
            if tool in READ_CONTINUITY:
                if request["approval_refs"] or request["expected_task_revision"] is not None:raise Invalid("Continuity query is read-only.")
                from .continuity_service import read_catalog
                project=Project.open(self._bound_root(root),self.registry);self._verify_context(request,project)
                data,warnings=read_catalog(tool,args,project,self.registry,request["task_id"])
                result=make_result(request,data=data,warnings=warnings,message="Read-only checkpoint eligibility completed.")
                self.registry.validate_result(result.as_dict());return result
            if tool in READ_REPO:
                if request["approval_refs"] or request["expected_task_revision"] is not None:raise Invalid("Read-only query cannot accept write authority.")
                from .verification_service import read_catalog
                project=Project.open(self._bound_root(root),self.registry);self._verify_context(request,project)
                data,warnings=read_catalog(tool,args,project,self.registry,request["task_id"])
                result=make_result(request,data=data,warnings=warnings,message="Read-only Phase 4 operation completed.")
                self.registry.validate_result(result.as_dict());return result
            if tool in READ_CONTEXT:
                if request["approval_refs"] or request["expected_task_revision"] is not None:raise Invalid("Read-only context cannot accept write authority.")
                from .context_service import read_catalog
                project=Project.open(self._bound_root(root),self.registry);self._verify_context(request,project)
                if tool=="skill.list" and request["task_id"] is not None:raise Invalid("Skill listing does not accept task.")
                data,warnings=read_catalog(tool,args,project,self.registry,request["task_id"])
                result=make_result(request,data=data,warnings=warnings,message="Read-only local context operation completed.")
                self.registry.validate_result(result.as_dict());return result
            if tool in READ_GOVERNANCE:
                if request["expected_task_revision"] is not None or request["approval_refs"]:
                    raise Invalid("Read-only governance requests do not accept authority or a write revision.")
                bound=self._bound_root(root)
                project=Project.open(bound,self.registry);self._verify_context(request,project)
                store=GovernanceStore(project,self.registry);view=store.view();task=view.task(request["task_id"])
                warnings=["Read-only local governance query; no record or action was executed."]
                if tool=="task.get":
                    data={"task_ref":task["record_id"],"revision":task["revision"],"state":task["state"]}
                    warnings.extend(["Mode: "+task["mode"]+"; risk: "+task["risk"]+".",
                                     "Scope ref: "+str(task["scope_ref"])+"; plan ref: "+str(task["plan_ref"])+"."])
                elif tool=="risk.assess":
                    if "changeset_ref" in args:raise Unavailable("Changeset evidence is deferred.")
                    risk,reasons=assess(args["operation"],args["paths"],task["risk"])
                    data={"risk":risk,"reason_codes":reasons,"required_approval_types":["plan"] if risk in ("R2","R3") else []}
                else:
                    from ..ports.clock import SystemClock
                    obs=None
                    if task["scope_ref"] and not args["network_required"] and args["classification"] in ("PUBLIC","INTERNAL"):
                        scope=current_scope(view,task)
                        if set(args["paths"])<=set(scope["allowed_paths"]) and not any(denied_path(x,scope["denied_paths"]) for x in args["paths"]):
                            try:obs=store.observe_paths(scope["allowed_paths"],scope["denied_paths"])
                            except AserfError:obs=None
                    d=evaluate(view,task,project.policy,project.policy_digest,args,SystemClock().now(),obs)
                    data={"decision_ref":digest({"domain":"aserf.transient-policy/v1","task":task["task_id"],"revision":task["revision"],"decision":d}),
                          "decision":d["decision"],"reason_codes":d["reason_codes"],"policy_digest":d["policy_digest"]}
                    warnings.append("Policy result is a transient assessment, not an approval, execution permission, or persisted receipt.")
                result=make_result(request,data=data,warnings=warnings,message="Read-only governance query completed.")
                self.registry.validate_result(result.as_dict());return result
            if request["task_id"] is not None or request["expected_task_revision"] is not None or request["approval_refs"]:
                raise Invalid("Bootstrap operations do not accept task authority.")
            warnings=[];data={};audit_ref=None
            if tool=="doctor":
                if root is None and (request["project_id"] is not None or request["policy_digest"] is not None):
                    raise Invalid("Project-bound doctor requires an explicit root.")
                profiles=args.get("profile_ids",[])
                if not set(profiles)<=self.registry.profiles or len(profiles)!=len(set(profiles)):
                    raise Invalid("Unknown or duplicate doctor profile.")
                adapter=args.get("adapter_id","generic")
                if adapter not in self.registry.adapters:raise Invalid("Unknown adapter.")
                missing=["workflow-later-phase-guards","skill-execution","managed-instruction-authority","native-verification","host-adapters","sqlite-projection"]
                warnings=["Python "+sys.version.split()[0]+"; schema registry loaded locally.",
                          "Report reference is a transient digest; nothing was written.",
                          "OS containment and actual host/tool capabilities not verified."]
                if adapter!="generic":warnings.append("Requested adapter is not implemented.")
                if profiles:warnings.append("Profiles are planned catalog metadata; tools were not probed.")
                if root is not None:
                    from ..infrastructure.filesystem import PathGuard
                    import os
                    g=PathGuard(root)
                    if os.path.lexists(g.target(".aserf",must_exist=False)):
                        p=Project.open(root,self.registry);self._verify_context(request,p)
                        health=GovernanceStore(p,self.registry).check()
                        if health.consistent:warnings.append("Registered project and committed local state validated.")
                        else:
                            missing.append("project-state-consistency");warnings.extend(health.limitations)
                    else:
                        if request["project_id"] is not None or request["policy_digest"] is not None:
                            raise Denied("No registered project at caller-bound root.","POLICY_PROJECT_MISMATCH")
                        missing.append("project-registration")
                        warnings.append("Explicit local root has no ASERF registration.")
                    warnings.append("Directory writability was not tested; doctor is read-only.")
                data={"capability_report_ref":digest({"domain":"aserf.doctor/v1","missing":missing,"warnings":warnings,
                                                    "catalog_digest":self.registry.catalog_digest()}),
                      "missing":missing,"warnings":warnings}
            elif tool=="project.init":
                bound=self._bound_root(root,args["root"])
                initializer=ProjectInitializer(self.registry)
                preview=initializer.preview(bound,args["name"],args["profile_ids"],args["policy_ref"])
                if request["project_id"] is not None and request["project_id"]!=preview.project_id:
                    raise Denied("Initialization project identity mismatch.","POLICY_PROJECT_MISMATCH")
                if request["policy_digest"] is not None:
                    if not preview.existing:raise Invalid("No initialized policy exists to bind.")
                    self._verify_context(request,Project.open(bound,self.registry))
                if request["dry_run"]:
                    warnings=["Dry-run only; no project files written.",
                              "For a new project config_digest in this preview is the stable proposal digest, not an initialized configuration digest."]
                    if preview.existing:warnings=["Existing identical initialization; no files written."]
                    data={"project_id":preview.project_id,"config_digest":preview.config_digest or preview.proposal_digest}
                    warnings.extend("Planned: "+x for x in preview.planned_paths)
                else:
                    if local_init_consent is None:raise ApprovalRequired()
                    p=initializer.initialize(bound,args["name"],args["profile_ids"],local_init_consent,args["policy_ref"])
                    data={"project_id":p.project_id,"config_digest":p.config_digest}
                    audit_ref="init-"+p.project_id
                    warnings=["Local-session initialization only; no enterprise authority established.",
                              "No consumer source changes or process execution performed."]
            else:
                bound=self._bound_root(root,args.get("root") if tool=="project.inspect" else None)
                p=Project.open(bound,self.registry);self._verify_context(request,p)
                if tool=="project.inspect":
                    data={"project_id":p.project_id,"config_digest":p.config_digest,
                          "capabilities":["local-schema-validation","initialized-filesystem-state","read-only-state-check"],
                          "limitations":["Phase 4 bounded repository and isolated synthetic-only verification; general runner and application evidence guards unavailable."]}
                elif tool=="config.validate":
                    if args["config_ref"]!=CONFIG or args.get("policy_ref",POLICY)!=POLICY:
                        raise Denied("ASERF validates only registered ASERF project and policy files.")
                    data={"config_digest":p.config_digest,"findings":[]}
                elif tool=="state.check":
                    report=GovernanceStore(p,self.registry).check(args.get("max_records",10000))
                    summary={"consistent":report.consistent,"transactions":report.transactions,"records":report.records,
                             "pending_stages":report.pending_stages,"lock_present":report.lock_present,
                             "limitations":list(report.limitations)}
                    data={"report_ref":digest(summary),"consistent":report.consistent,"missing_refs":list(report.missing_refs)}
                    warnings=["Committed transactions: "+str(report.transactions if report.transactions is not None else "unknown")+"; records: "+str(report.records if report.records is not None else "unknown")+"; pending stages: "+str(report.pending_stages if report.pending_stages is not None else "unknown")+".",
                              "Report reference is a transient digest; no state report was persisted."]+list(report.limitations)
                    if not report.consistent:
                        return make_result(request,data=data,warnings=warnings,error=Integrity("State check blocked or incomplete; review before mutation."))
            result=make_result(request,data=data,warnings=warnings,message="Local operation completed.",audit_event_ref=audit_ref)
            self.registry.validate_result(result.as_dict())
            return result
        except AserfError as error:
            return make_result(request,error=error)
        except (OSError,ValueError):
            return make_result(request,error=Integrity("Local operation could not be completed safely."))
