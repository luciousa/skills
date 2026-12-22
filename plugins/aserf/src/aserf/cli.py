"""ASERF local CLI. JSON output is one envelope; prompts and prose go to stderr."""
from __future__ import annotations
import argparse
import sys
from typing import Sequence, Any
from . import __version__
from .application.service import Service,envelope,make_result,READ_CONTEXT,READ_GOVERNANCE,READ_REPO,READ_CONTINUITY,READ_DELIVERY
from .application.project import Project,ProjectInitializer,LocalInitConsent,CONFIG,POLICY
from .domain.errors import AserfError, Invalid, ApprovalRequired, Integrity
from .domain.jsoncodec import canonical_bytes, loads, MAX_JSON_BYTES, digest
from .infrastructure.governance_store import GovernanceStore, Consent
from .domain.governance import ACTIONS
from uuid import uuid4

class Parser(argparse.ArgumentParser):
    def error(self,message: str) -> None:
        # argparse error text can echo raw untrusted args; do not include it.
        raise Invalid("Invalid CLI arguments; consult --help.")

def parser() -> Parser:
    p=Parser(prog="aserf",description="ASERF Phase 6B.1 closed synthetic application verification")
    p.add_argument("--version",action="version",version=__version__)
    p.add_argument("--json",action="store_true",help="Emit one structured result to stdout (any command position).")
    subs=p.add_subparsers(dest="group",required=True)
    d=subs.add_parser("doctor");d.add_argument("--profile",action="append",default=[]);d.add_argument("--adapter",default="generic");d.add_argument("--root")
    pr=subs.add_parser("project").add_subparsers(dest="action",required=True)
    init=pr.add_parser("init");init.add_argument("--root",required=True);init.add_argument("--name",required=True)
    init.add_argument("--enable-synthetic-verification",action="store_true",help="Local new generic-only project opt-in; fixed synthetic command only.");init.add_argument("--enable-synthetic-application",action="store_true",help="Separate closed native application fixture opt-in.");init.add_argument("--profile",action="append",default=[]);init.add_argument("--policy-ref",default=POLICY)
    m=init.add_mutually_exclusive_group();m.add_argument("--dry-run",action="store_true");m.add_argument("--apply",action="store_true")
    inspect=pr.add_parser("inspect");inspect.add_argument("--root",required=True)
    conf=subs.add_parser("config").add_subparsers(dest="action",required=True).add_parser("validate")
    conf.add_argument("--root",required=True);conf.add_argument("--config-ref",default=CONFIG);conf.add_argument("--policy-ref",default=POLICY)
    state_sub=subs.add_parser("state").add_subparsers(dest="action",required=True)
    st=state_sub.add_parser("check");st.add_argument("--root",required=True);st.add_argument("--max-records",type=int,default=10000)
    backup=state_sub.add_parser("backup",help="Preview or confirm private bounded metadata backup.");backup.add_argument("--root",required=True);backup.add_argument("--ref",required=True)
    bm=backup.add_mutually_exclusive_group();bm.add_argument("--dry-run",action="store_true");bm.add_argument("--apply",action="store_true")
    restore=state_sub.add_parser("restore-preview",help="Validate backup; never replace active state.");restore.add_argument("--root",required=True);restore.add_argument("--ref",required=True)
    fixture=state_sub.add_parser("restore-fixture",help="Physically restore a verified backup into a new private inert synthetic slot.")
    fixture.add_argument("--root",required=True);fixture.add_argument("--ref",required=True);fixture.add_argument("--target",required=True)
    fm=fixture.add_mutually_exclusive_group();fm.add_argument("--dry-run",action="store_true");fm.add_argument("--apply",action="store_true")
    ri=state_sub.add_parser("restore-inspect",help="Verify an inert restore slot.");ri.add_argument("--root",required=True);ri.add_argument("--target",required=True)
    migration=state_sub.add_parser("migration-check",help="Check exact schema compatibility without transformation.");migration.add_argument("--root",required=True);migration.add_argument("--ref",required=True);migration.add_argument("--target-version",required=True)
    for label in ("repair-active","repair-reconcile"):
        repair=state_sub.add_parser(label,help="Same-head synthetic journal repair; retains displaced generation.")
        repair.add_argument("--root",required=True);repair.add_argument("--target",required=True)
        if label=="repair-active":repair.add_argument("--ref",required=True)
        mode=repair.add_mutually_exclusive_group();mode.add_argument("--dry-run",action="store_true");mode.add_argument("--apply",action="store_true")
    repair=state_sub.add_parser("repair-inspect");repair.add_argument("--root",required=True);repair.add_argument("--target",required=True)
    bm2=state_sub.add_parser("migrate-backup",help="Convert v1 backup to inert v2 content-addressed envelope.")
    bm2.add_argument("--root",required=True);bm2.add_argument("--ref",required=True);bm2.add_argument("--target",required=True)
    mode=bm2.add_mutually_exclusive_group();mode.add_argument("--dry-run",action="store_true");mode.add_argument("--apply",action="store_true")
    mi=state_sub.add_parser("migration-inspect");mi.add_argument("--root",required=True);mi.add_argument("--target",required=True)
    recover=subs.add_parser("recover",help="Inspect or explicitly quarantine uncommitted state.");recover.add_argument("--root",required=True);recover.add_argument("--kind",choices=["inspect","stage","lock","reconcile"],required=True);recover.add_argument("--ref")
    rm=recover.add_mutually_exclusive_group();rm.add_argument("--dry-run",action="store_true");rm.add_argument("--apply",action="store_true")

    gov=subs.add_parser("govern",help="Preview locally governed metadata operation; apply requires exact interactive confirmation.")
    gov.add_argument("--root",required=True);gov.add_argument("--action",choices=sorted(ACTIONS-{"verification.prepare"}),required=True)
    gov.add_argument("--task-id");gov.add_argument("--expected-revision",type=int);gov.add_argument("--request-id")
    gov.add_argument("--args-json",default="{}",help="Strict JSON proposal fields only; no secrets.")
    gm=gov.add_mutually_exclusive_group();gm.add_argument("--dry-run",action="store_true");gm.add_argument("--apply",action="store_true")
    q=subs.add_parser("query",help="Read-only catalog task/risk/policy query.")
    q.add_argument("--root",required=True);q.add_argument("--tool",required=True,choices=sorted(READ_CONTEXT|READ_GOVERNANCE|READ_REPO|READ_CONTINUITY|READ_DELIVERY))
    q.add_argument("--task-id");q.add_argument("--args-json",default="{}")
    local=subs.add_parser("inspect",help="Observe local declarative skill, instruction, context, memory or historical packet.")
    local.add_argument("--root",required=True);local.add_argument("--kind",required=True,choices=["skills","instructions","context","memory","packet","commands","repository","repository-diff","invocation","verification-trace","checkpoint","handoff","review","delivery-trace","completion-gates","completion","delivery-contract","synthetic-application","synthetic-application-run","fixture-contract","fixture-signing-subject","fixture-status"])
    local.add_argument("--task-id");local.add_argument("--args-json",default="{}")
    verify=subs.add_parser("verify",help="Preview or explicitly execute isolated synthetic command only.")
    for arg in ("root","task-id"):verify.add_argument("--"+arg,required=True)
    verify.add_argument("--expected-revision",type=int,required=True);verify.add_argument("--request-id")
    verify.add_argument("--args-json",required=True)
    vm=verify.add_mutually_exclusive_group();vm.add_argument("--dry-run",action="store_true");vm.add_argument("--apply",action="store_true")
    raw=subs.add_parser("request",help="Read one JSON request from stdin; no mutation.")
    raw.add_argument("--root",help="Explicit caller-bound root for project operations.")
    return p

def _emit(result: Any, json_mode: bool) -> int:
    d=result.as_dict()
    if json_mode: sys.stdout.write(canonical_bytes(d).decode("utf-8")+"\n")
    else:
        # Render only controlled messages and typed safe data; never raw exceptions.
        target=sys.stdout if result.exit_code==0 else sys.stderr
        target.write(d["status"].upper()+": "+d["message"]+"\n")
        if d["error_code"]:target.write("Reason: "+d["error_code"]+"\n")
        for w in d["warnings"]:target.write("- "+w+"\n")
        if d["data"]:target.write(canonical_bytes(d["data"]).decode("utf-8")+"\n")
    return result.exit_code

def main(argv: Sequence[str]|None=None) -> int:
    args=list(sys.argv[1:] if argv is None else argv)
    json_mode="--json" in args
    args=[a for a in args if a!="--json"]
    request=None
    try:
        a=parser().parse_args(args)
        service=Service();registry=service.registry
        root=getattr(a,"root",None);consent=None
        if a.group=="state" and a.action in ("migrate-backup","migration-inspect"):
            from .infrastructure import backup_migration as migration
            json_mode=True;store=GovernanceStore(Project.open(root,registry),registry)
            result=migration.preview(store,a.ref,a.target) if a.action=="migrate-backup" else migration.inspect(store,a.target)
            if getattr(a,"apply",False):
                if not sys.stdin.isatty() or not sys.stderr.isatty():raise ApprovalRequired("Migration requires interactive local confirmation.")
                phrase="CONFIRM "+result["proposal_digest"]
                sys.stderr.write(canonical_bytes(result).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
                if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Migration confirmation did not match.")
                result=migration.apply(store,a.ref,a.target,result["proposal_digest"],True)
            sys.stdout.write(canonical_bytes(result).decode()+"\n");return 0
        if a.group=="state" and a.action in ("repair-active","repair-inspect","repair-reconcile"):
            from .infrastructure import active_restore as repair
            json_mode=True;store=GovernanceStore(Project.open(root,registry),registry)
            result=repair.preview(store,a.ref,a.target) if a.action=="repair-active" else repair.inspect(store,a.target)
            if getattr(a,"apply",False):
                if not sys.stdin.isatty() or not sys.stderr.isatty():raise ApprovalRequired("Repair requires interactive local confirmation.")
                if "proposal_digest" not in result:raise Invalid("Repair already resolved.")
                phrase="CONFIRM "+result["proposal_digest"]
                sys.stderr.write(canonical_bytes(result).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
                if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Repair confirmation did not match.")
                result=repair.apply(store,a.ref,a.target,result["proposal_digest"],True) if a.action=="repair-active" else repair.reconcile(store,a.target,result["proposal_digest"],True)
            sys.stdout.write(canonical_bytes(result).decode()+"\n");return 0
        if a.group=="state" and a.action in ("restore-fixture","restore-inspect","migration-check"):
            from .infrastructure.fixture_restore import preview_restore,make_restore,inspect_restore,migration_check
            json_mode=True;project=Project.open(root,registry);store=GovernanceStore(project,registry)
            if a.action=="migration-check":result=migration_check(store,a.ref,a.target_version)
            elif a.action=="restore-inspect":result=inspect_restore(store,a.target)
            else:
                result=preview_restore(store,a.ref,a.target)
                if a.apply:
                    if not sys.stdin.isatty() or not sys.stderr.isatty():raise ApprovalRequired("Fixture restore requires interactive local confirmation.")
                    phrase="CONFIRM "+result["proposal_digest"]
                    sys.stderr.write(canonical_bytes(result).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
                    if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Fixture restore confirmation did not match.")
                    result=make_restore(store,a.ref,a.target,result["proposal_digest"],True)
            sys.stdout.write(canonical_bytes(result).decode()+"\n");return 0
        if a.group=="recover" or (a.group=="state" and a.action in ("backup","restore-preview")):
            json_mode=True;project=Project.open(root,registry);store=GovernanceStore(project,registry)
            if a.group=="recover":
                from .infrastructure.recovery import inspect_recovery,proposal,apply_recovery
                if a.kind=="inspect":
                    if a.ref is not None or a.apply:raise Invalid("Recovery inspection needs no ref or apply.")
                    result=inspect_recovery(store)
                else:
                    if a.ref is None:raise Invalid("Exact recovery reference required.")
                    result=proposal(store,a.kind,a.ref)
                    if a.apply:
                        if not sys.stdin.isatty() or not sys.stderr.isatty():raise ApprovalRequired("Recovery requires interactive local confirmation.")
                        phrase="CONFIRM "+result["proposal_digest"]
                        sys.stderr.write(canonical_bytes(result).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
                        if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Recovery confirmation did not match.")
                        result=apply_recovery(store,a.kind,a.ref,result["proposal_digest"],True)
            else:
                from .infrastructure.backup import backup_preview,make_backup,restore_preview
                if a.action=="restore-preview":result=restore_preview(store,a.ref)
                else:
                    result=backup_preview(store,a.ref)
                    if a.apply:
                        if not sys.stdin.isatty() or not sys.stderr.isatty():raise ApprovalRequired("Backup requires interactive local confirmation.")
                        phrase="CONFIRM "+result["proposal_digest"]
                        sys.stderr.write(canonical_bytes(result).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
                        if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Backup confirmation did not match.")
                        result=make_backup(store,a.ref,result["proposal_digest"],True)
            sys.stdout.write(canonical_bytes(result).decode()+"\n");return 0
        if a.group in ("govern","verify"):
            json_mode=True
            project=Project.open(root,registry);store=GovernanceStore(project,registry)
            key=a.request_id or "gov-"+uuid4().hex
            intent={"action":"verification.prepare" if a.group=="verify" else a.action,"project_id":project.project_id,"task_id":a.task_id,
                    "expected_revision":a.expected_revision,"request_id":key,
                    "correlation_id":"corr-"+digest(key)[7:39],"policy_digest":project.policy_digest,
                    "args":loads(a.args_json)}
            action=intent["action"]
            request={"tool_id":"govern.local","request_id":key,"correlation_id":intent["correlation_id"]}
            proposal=store.preview(intent)
            preview={"schema":"aserf.local-governance-preview/v1","action":action,"request_id":key,
                     "task_id":a.task_id,"expected_revision":a.expected_revision,"proposal_digest":proposal.digest,
                     "replay":proposal.replay,"summary":proposal.summary,"warning":"Apply explicitly confirms one fixed isolated synthetic process attempt; closed synthetic fixture only, no general application acceptance or organization authority." if a.group=="verify" else "Closed fixture effect only; explicit synthetic authority and confirmation." if action in ("fixture.mutate","fixture.verify") else "Local metadata only; no application/process execution or organization authority."}
            if not a.apply:
                sys.stdout.write(canonical_bytes(preview).decode()+"\n");return 0
            if not sys.stdin.isatty() or not sys.stderr.isatty():
                raise ApprovalRequired("Governance apply requires an interactive local terminal.")
            phrase="CONFIRM "+proposal.digest
            sys.stderr.write(canonical_bytes(preview).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
            if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Governance confirmation did not match.")
            receipt=store.commit(intent,Consent(proposal.digest,True))
            prepared=None
            if a.group=="verify":
                if receipt.replayed:raise ApprovalRequired("Prior pending invocation is never automatically relaunched; inspect and reconcile.")
                prepared=receipt
                receipt=store.execute_prepared(intent,receipt)
            elif action in ("fixture.mutate","fixture.verify"):
                from .infrastructure.fixture_execution import execute
                if receipt.replayed:raise ApprovalRequired("Prior fixture invocation is never relaunched; inspect and reconcile.")
                prepared=receipt;receipt=execute(store,intent,receipt)
            output={"schema":"aserf.local-governance-result/v1","action":action,"request_id":key,
                    "transaction_id":receipt.transaction_id,"event_ref":receipt.event_ref,"task_revision":receipt.task_revision,
                    "replayed":receipt.replayed,"data":receipt.data,"warning":"Fixed synthetic-only attempt; no general application acceptance." if a.group=="verify" else "Closed fixture effect only; see actual receipt." if action in ("fixture.mutate","fixture.verify") else "Metadata commit only; no native action or application edits."}
            if prepared is not None:output.update(action="verification.run" if a.group=="verify" else action,pending_transaction_id=prepared.transaction_id,pending_event_ref=prepared.event_ref)
            sys.stdout.write(canonical_bytes(output).decode()+"\n");return (0 if receipt.data.get("check_outcome")=="pass" else 6 if receipt.data.get("execution_status")=="blocked" else 7 if receipt.data.get("execution_status") in ("timeout","interrupted","unknown") else 5 if receipt.data.get("execution_status")=="conflict" else 9) if a.group=="verify" else 7 if action in ("fixture.mutate","fixture.verify","fixture.reconcile") and receipt.data.get("outcome")=="unknown" else 3 if action in ("completion.prepare","completion.finalize") and receipt.data.get("outcome")=="blocked" else 0
        if a.group=="inspect":
            json_mode=True
            if a.kind in ("fixture-contract","fixture-signing-subject","fixture-status"):
                from .infrastructure.fixture_execution import inspect
                project=Project.open(root,registry);result=inspect(GovernanceStore(project,registry),a.task_id,a.kind,loads(a.args_json))
                sys.stdout.write(canonical_bytes(result).decode()+"\n");return 0
            if a.kind in ("review","delivery-trace","completion-gates","completion","delivery-contract"):
                from .application.delivery_service import inspect_local
            elif a.kind in ("checkpoint","handoff"):
                from .application.continuity_service import inspect_local
            elif a.kind in ("commands","repository","repository-diff","invocation","verification-trace","synthetic-application","synthetic-application-run"):
                from .application.verification_service import inspect_local
            else:
                from .application.context_service import inspect_local
            project=Project.open(root,registry);request={"tool_id":"inspect.local"}
            result=inspect_local(project,registry,a.kind,a.task_id,loads(a.args_json))
            sys.stdout.write(canonical_bytes(result).decode()+"\n");return 0
        if a.group=="query":
            project=Project.open(root,registry)
            request=envelope(a.tool,loads(a.args_json),project_id=project.project_id,policy_digest=project.policy_digest)
            request["task_id"]=a.task_id
            return _emit(service.dispatch(request,root=root),json_mode)
        if a.group=="request":
            json_mode=True
            raw=sys.stdin.buffer.read(MAX_JSON_BYTES+1)
            request=loads(raw)
            if not isinstance(request,dict):raise Invalid("Request must be a JSON object.")
            # Never grant write authority based on JSON actor, flags, or approvals.
            return _emit(service.dispatch(request,root=root),True)
        if a.group=="doctor":
            request=envelope("doctor",{"profile_ids":a.profile,"adapter_id":a.adapter})
        elif a.group=="project" and a.action=="init":
            profiles=a.profile or ["generic"]
            if a.enable_synthetic_verification or a.enable_synthetic_application:
                init=ProjectInitializer(registry);preview=init.preview(root,a.name,profiles,a.policy_ref,synthetic=a.enable_synthetic_verification,synthetic_application=a.enable_synthetic_application)
                phrase="INITIALIZE "+preview.proposal_digest
                info={"schema":"aserf.local-synthetic-init/v1","project_id":preview.project_id,"proposal_digest":preview.proposal_digest,"allowed_command_ids":["synthetic.application" if a.enable_synthetic_application else "synthetic.equal"],"planned_paths":list(preview.planned_paths),"warning":"New generic-only closed synthetic opt-in; no general application command permission."}
                if not a.apply:sys.stdout.write(canonical_bytes(info).decode()+"\n");return 0
                if not sys.stdin.isatty() or not sys.stderr.isatty():raise ApprovalRequired("Initialization apply requires interactive local terminal.")
                sys.stderr.write(canonical_bytes(info).decode()+"\nType exact confirmation: "+phrase+"\n");sys.stderr.flush()
                if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Initialization confirmation did not match.")
                project=init.initialize(root,a.name,profiles,LocalInitConsent(preview.proposal_digest,True),a.policy_ref,synthetic=a.enable_synthetic_verification,synthetic_application=a.enable_synthetic_application)
                sys.stdout.write(canonical_bytes({**info,"config_digest":project.config_digest,"policy_digest":project.policy_digest}).decode()+"\n");return 0
            request=envelope("project.init",{"root":a.root,"name":a.name,"profile_ids":profiles,"policy_ref":a.policy_ref},dry_run=not a.apply)
            if a.apply:
                # Validate before showing the actual candidate. TTY confirmation is
                # limited local-session consent, not a role/organization approval.
                registry.validate_request(request)
                preview=ProjectInitializer(registry).preview(root,a.name,profiles,a.policy_ref)
                if not sys.stdin.isatty() or not sys.stderr.isatty():
                    raise ApprovalRequired("Initialization apply requires an interactive local terminal.")
                phrase="INITIALIZE "+preview.proposal_digest
                sys.stderr.write("Initialize only ASERF metadata for the selected root.\n"
                                 "Planned paths: "+", ".join(preview.planned_paths or ("none (already initialized)",))+"\n"
                                 "Confirm the exact proposal by typing: "+phrase+"\n")
                sys.stderr.flush()
                if sys.stdin.readline().strip()!=phrase:raise ApprovalRequired("Initialization confirmation did not match.")
                consent=LocalInitConsent(preview.proposal_digest,True)
        elif a.group=="project" and a.action=="inspect":
            request=envelope("project.inspect",{"root":a.root})
        elif a.group=="config":
            request=envelope("config.validate",{"config_ref":a.config_ref,"policy_ref":a.policy_ref})
        else:
            request=envelope("state.check",{"max_records":a.max_records})
            project=Project.open(root,registry)
            request["project_id"]=project.project_id;request["policy_digest"]=project.policy_digest
        return _emit(service.dispatch(request,root=root,local_init_consent=consent),json_mode)
    except AserfError as exc:
        return _emit(make_result(request,error=exc),json_mode)
    except KeyboardInterrupt:
        return _emit(make_result(request,error=AserfError("INTERRUPTED","Local operation interrupted; inspect state before retry.",7,"interrupted")),json_mode)
    except (OSError,ValueError):
        return _emit(make_result(request,error=Integrity("Local operation could not be completed safely.")),json_mode)
    except Exception:
        return _emit(make_result(request,error=AserfError("INTERNAL_FAILURE","Unexpected internal failure; inspect state before retry.",9,"failed")),json_mode)
