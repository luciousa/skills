"""Synthetic-only delivery, evidence currency, restore rehearsal tests."""
import hashlib,json,os,struct,subprocess,sys,tempfile,unittest
from pathlib import Path
from uuid import uuid4
from unittest.mock import patch
from aserf.application.project import ProjectInitializer,LocalInitConsent,baseline_policy,validate_policy
from aserf.application.service import Service,envelope
from aserf.application.verification_service import inspect_local
from aserf.infrastructure.resources import ContractRegistry
from aserf.infrastructure.governance_store import GovernanceStore,Consent
from aserf.infrastructure.repository import observe_repository,parse_index,ignored
from aserf.infrastructure.synthetic_runner import executable_binding,execute_fixed,normalized
from aserf.domain.verification import command_manifest,validate_command,outcome_valid
from aserf.domain.errors import AserfError
from aserf.domain.jsoncodec import digest,canonical_bytes

from aserf.application.continuity_service import checkpoint_view,inspect_local as continuity_inspect
from aserf.infrastructure.recovery import (STAGING,LOCK,GUARD,RECOVERY,proposal,apply_recovery,lock_status,inspect_recovery,recovery_guard,host_identity)
from aserf.infrastructure.backup import ROOT,backup_preview,make_backup,restore_preview,read_backup
import shutil
from aserf.domain.delivery import REQUIREMENT,CRITERIA
from aserf.application.delivery_service import inspect_local as delivery_inspect
from aserf.infrastructure.fixture_restore import ROOT as RESTORES,preview_restore,make_restore,inspect_restore,migration_check
from aserf.infrastructure.backup import BackupReplay,read_copy
from aserf.domain.governance import instant,utc
from datetime import timedelta
class DeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);(self.root/"fixture.txt").write_text("Synthetic source\n")
        self.git("init","-q");self.git("add","fixture.txt");self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Fixture")
        self.init();self.tid=self.rev=None
    def git(self,*args):
        subprocess.run(["git","-C",str(self.root),*args],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={**os.environ,"GIT_CONFIG_GLOBAL":"/dev/null","GIT_CONFIG_SYSTEM":"/dev/null","GIT_TERMINAL_PROMPT":"0"})
    def init(self):
        i=ProjectInitializer(self.registry);q=i.preview(self.root,"Synthetic",["generic"],synthetic=True);self.project=i.initialize(self.root,"Synthetic",["generic"],LocalInitConsent(q.proposal_digest,True),synthetic=True);self.store=GovernanceStore(self.project,self.registry)
    def intent(self,action,args,**kw):
        key="req-"+uuid4().hex
        return {"action":action,"project_id":self.project.project_id,"task_id":self.tid,"expected_revision":self.rev,"request_id":key,"correlation_id":key,"policy_digest":self.project.policy_digest,"args":args,**kw}
    def apply(self,action,args,**kw):
        i=self.intent(action,args,**kw);q=self.store.preview(i);r=self.store.commit(i,Consent(q.digest,True));self.rev=r.task_revision
        if action=="task.create":self.tid=r.data["task_id"]
        return i,r
    def fail_action(self,action,args):
        before=self.store.check().transactions
        with self.assertRaises(AserfError):self.apply(action,args)
        self.assertEqual(self.store.check().transactions,before)
    def transition(self,state):return self.apply("task.transition",{"target_state":state,"reason":"Synthetic"})
    def scoped(self,paths=None,mode="IMPLEMENT",native=True):
        self.apply("task.create",{"title":"Synthetic","intent":"Synthetic test","mode":mode,"risk":"R1"},task_id=None,expected_revision=None)
        self.transition("DISCOVERY");self.apply("scope.set",{"allowed_paths":paths or ["fixture.txt"],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state"]+(["native_verification"] if native else []),"classification_limit":"INTERNAL","instructions_reviewed":True})
    def approved(self):
        self.scoped();self.transition("PLANNING")
        _,r=self.apply("requirement.upsert",{"kind":"functional","statement":"Synthetic application requirement","priority":"P0","acceptance_criteria":[{"criterion_id":"crit-1","statement":"Application check remains unverified","required":True,"evidence_kind":"test"}]})
        self.apply("plan.draft",{"steps":[{"step_id":"step-1","title":"Fixture","depends_on":[],"affected_paths":["fixture.txt"],"requirement_refs":[r.data["requirement_ref"]],"verification_ids":["crit-1"]}],"verification_ids":["crit-1"],"rollback":"No change"})
        self.transition("AWAITING_APPROVAL");self.apply("approval.grant",{"expires_in_hours":1});self.transition("APPROVED")
    def obs(self):
        p=self.store.view();return observe_repository(self.project,p,p.task(self.tid))
    def capture(self):return self.apply("repo.capture",{})[1].data["snapshot_ref"]
    def prep_args(self,ref,left=1,right=1):return {"command_id":"synthetic.equal","args":{"left":left,"right":right},"timeout_seconds":5,"baseline_ref":ref}
    def query(self,tool,args,task=True):
        q=envelope(tool,args,project_id=self.project.project_id,policy_digest=self.project.policy_digest);q["task_id"]=self.tid if task else None
        return Service(self.registry).dispatch(q,root=self.root)
    def cp(self,suspend=True):
        return self.apply("checkpoint.create",{"suspend":suspend,"reason_code":"manual"})[1].data
    def cv(self,ref):
        return checkpoint_view(self.store,self.tid,ref)["validation"]
    def resume(self,ref,target="DISCOVERY"):
        return self.apply("task.resume",{"checkpoint_ref":ref,"target_state":target})[1].data
    def handoff(self,ref,**kw):
        return self.apply("handoff.create",{"checkpoint_ref":ref,"classification":"INTERNAL","max_bytes":65536,**kw})[1].data
    def stage(self,token="ab"*16):
        path=STAGING+"/"+token
        self.store.guard.mkdir_new(path);self.store.guard.write_new(path+"/record-00.json",b"incomplete synthetic bytes")
        return token
    def quarantine(self,kind,ref):
        p=proposal(self.store,kind,ref);return p,apply_recovery(self.store,kind,ref,p["proposal_digest"],True)
    def backup(self,ref="backup-one"):
        p=backup_preview(self.store,ref);return make_backup(self.store,ref,p["proposal_digest"],True)
    def planning(self,*,custom=False):
        self.scoped(mode="PLAN_ONLY",native=False);self.transition("PLANNING")
        self.criteria=[{"criterion_id":"criterion-"+str(n),"statement":v,"required":True,"evidence_kind":k} for n,(k,v) in enumerate(CRITERIA.items())]
        self.req=self.apply("requirement.upsert",{"kind":"constraint","statement":"Custom application claim" if custom else REQUIREMENT,"priority":"P0","acceptance_criteria":self.criteria})[1].data["requirement_ref"]
        self.ids=[c["criterion_id"] for c in self.criteria]
        self.plan=self.apply("plan.draft",{"steps":[{"step_id":"step-1","title":"Planning fixture","depends_on":[],"affected_paths":["fixture.txt"],"requirement_refs":[self.req],"verification_ids":self.ids}],"verification_ids":self.ids,"rollback":"No application change"})[1].data["plan_ref"]
    def diff(self):
        self.baseline=self.capture();self.delta=self.apply("repo.diff",{"baseline_ref":self.baseline})[1].data["changeset_ref"];return self.delta
    def review(self,findings=None,*,fresh=True):
        if fresh:self.diff()
        self.rd=self.apply("review.record",{"changeset_ref":self.delta,"findings":findings or []})[1].data
        self.review_ref=self.rd["review_ref"];return self.rd
    def trace(self):
        return [self.apply("trace.record",{"criterion_ref":c,"review_ref":self.review_ref})[1].data for c in self.ids]
    def gate(self,final=False):
        return delivery_inspect(self.project,self.registry,"completion-gates",self.tid,{"review_ref":self.review_ref,"final":final})
    def ready(self):
        return self.apply("completion.prepare",{"review_ref":self.review_ref})[1].data
    def finish(self):
        return self.apply("completion.finalize",{"review_ref":self.review_ref})[1].data
    def complete(self):
        self.planning();self.review();self.trace();self.assertTrue(self.ready()["eligible"]);return self.finish()
    def finding(self,severity="high"):
        return {"severity":severity,"statement":"Synthetic local finding, no independent attestation","requirement_refs":[self.req],"evidence_refs":[]}
    def restore(self,ref="restore-one"):
        q=preview_restore(self.store,"backup-one",ref);return make_restore(self.store,"backup-one",ref,q["proposal_digest"],True)
    def evidence_query(self,refs,snapshot):
        return self.query("evidence.validate",{"evidence_refs":refs,"snapshot_ref":snapshot}).as_dict()
    def test_plan_completion(self):
        before=(self.root/"fixture.txt").read_bytes();r=self.complete();self.assertEqual(r["outcome"],"completed");self.assertFalse(r["application_verified"])
        self.assertEqual((self.root/"fixture.txt").read_bytes(),before);self.assertEqual(self.store.view().task(self.tid)["state"],"COMPLETED");self.assertTrue(self.store.check().consistent)
    def test_scope_contract_preview(self):
        v=delivery_inspect(self.project,self.registry,"delivery-contract",None,{});self.assertEqual(v["requirement_statement"],REQUIREMENT);self.assertEqual(len(v["criteria"]),3)
    def test_complete_receipt_historical(self):
        r=self.complete();v=delivery_inspect(self.project,self.registry,"completion",self.tid,{"ref":r["completion_ref"]})
        self.assertTrue(v["historical_only"]);self.assertEqual(v["completion"]["outcome"],"completed");self.assertFalse(v["historical_result"]["application_verified"])
    def test_end_to_end_handoff_context_restore(self):
        self.planning();c=self.cp();h=self.handoff(c["checkpoint_ref"]);self.resume(h["checkpoint_ref"],"PLANNING")
        scope=self.store.view().task(self.tid)["scope_ref"]
        packet=self.apply("context.capture",{"skill_refs":["requirements-analysis"],"source_refs":[scope,self.req,self.plan],"max_bytes":24000,"classification":"INTERNAL"})[1].data
        self.assertEqual(packet["omitted_count"],0);self.assertEqual(self.review()["disposition"],"advisory");self.trace();self.assertTrue(self.ready()["eligible"]);self.assertEqual(self.finish()["outcome"],"completed")
        self.backup();r=self.restore();self.assertTrue(r["semantic_replay_verified"]);self.assertFalse(r["live_activation"]);self.assertEqual(r["task_count"],1);self.assertTrue(self.store.check().consistent)
    def test_resume_without_context_blocks(self):
        self.planning();c=self.cp();self.resume(c["checkpoint_ref"],"PLANNING");r=self.review();self.assertIn("FRESH_CONTEXT_REQUIRED",r["automatic_reason_codes"])
    def test_resume_context_missing_plan(self):
        self.planning();c=self.cp();self.resume(c["checkpoint_ref"],"PLANNING")
        self.apply("context.capture",{"skill_refs":["requirements-analysis"],"source_refs":[self.req],"max_bytes":12000,"classification":"INTERNAL"})
        self.assertIn("FRESH_CONTEXT_REQUIRED",self.review()["automatic_reason_codes"])
    def test_review_local_independence(self):
        self.planning();r=self.review();self.assertEqual(r["independence_status"],"unverified");self.assertEqual(r["disposition"],"advisory");self.assertNotEqual(r["disposition"],"approved")
    def test_review_forged_reviewer(self):
        self.planning();self.diff();self.fail_action("review.record",{"changeset_ref":self.delta,"findings":[],"reviewer":{"kind":"human-local","ref":"independent"}})
    def test_review_secret_rejected(self):
        self.planning();self.diff();f=self.finding();f["statement"]="password=FAKE_TEST_SECRET_ABC";self.fail_action("review.record",{"changeset_ref":self.delta,"findings":[f]})
    def test_review_finding_bound(self):
        self.planning();self.diff();self.fail_action("review.record",{"changeset_ref":self.delta,"findings":[self.finding()]*5})
    def test_manual_high_blocks(self):
        self.planning();r=self.review([self.finding()]);self.assertEqual(r["disposition"],"changes_required");self.trace()
        report=self.ready();self.assertEqual(report["outcome"],"blocked");self.assertIn(r["finding_refs"][0],report["open_blocking_findings"])
    def test_manual_medium_blocks(self):
        self.planning();self.review([self.finding("medium")]);self.trace();self.assertFalse(self.ready()["eligible"])
    def test_low_finding_advisory(self):
        self.planning();self.review([self.finding("low")]);self.trace();self.assertTrue(self.ready()["eligible"]);self.assertEqual(self.finish()["outcome"],"completed")
    def test_manual_blocker_not_overridden(self):
        self.planning();r=self.review([self.finding("blocker")]);f=r["finding_refs"][0];self.review();self.trace()
        self.fail_action("finding.resolve",{"finding_ref":f,"review_ref":self.review_ref});self.assertFalse(self.ready()["eligible"])
    def test_automatic_blocker_resolve(self):
        self.planning();self.diff();(self.root/"fixture.txt").write_text("changed");first=self.review(fresh=False)
        self.assertIn("SCOPED_BYTES_CHANGED",first["automatic_reason_codes"]);f=first["automatic_finding_ref"]
        (self.root/"fixture.txt").write_text("Synthetic source\n");r=self.review(fresh=False);self.assertEqual(r["automatic_reason_codes"],[])
        new=self.apply("finding.resolve",{"finding_ref":f,"review_ref":r["review_ref"]})[1].data;self.assertEqual(new["status"],"resolved");self.trace();self.assertTrue(self.ready()["eligible"])
    def test_automatic_blocker_unresolved_same_review(self):
        self.planning();self.diff();(self.root/"fixture.txt").write_text("changed");r=self.review(fresh=False)
        self.fail_action("finding.resolve",{"finding_ref":r["automatic_finding_ref"],"review_ref":r["review_ref"]})
    def test_review_wrong_task_changeset(self):
        self.planning();c=self.diff();self.planning();self.fail_action("review.record",{"changeset_ref":c,"findings":[]})
    def test_custom_claim_not_run(self):
        self.planning(custom=True);self.review();self.assertTrue(all(x["outcome"]=="not_run" for x in self.trace()));r=self.ready();self.assertFalse(r["eligible"]);self.assertEqual(len(r["missing_criteria"]),3)
    def test_forged_trace_outcome(self):
        self.planning();self.review();self.fail_action("trace.record",{"criterion_ref":self.ids[0],"review_ref":self.review_ref,"outcome":"pass"})
    def test_unknown_criterion(self):
        self.planning();self.review();self.fail_action("trace.record",{"criterion_ref":"unknown","review_ref":self.review_ref})
    def test_missing_trace(self):
        self.planning();self.review();r=self.ready();self.assertEqual(r["outcome"],"blocked");self.assertEqual(len(r["missing_criteria"]),3)
    def test_trace_idempotent(self):
        self.planning();self.review();i,r=self.apply("trace.record",{"criterion_ref":self.ids[0],"review_ref":self.review_ref});p=self.store.preview(i);self.assertTrue(self.store.commit(i,Consent(p.digest,True)).replayed)
    def test_trace_stale_after_new_review(self):
        self.planning();self.review();self.trace();self.review();r=self.gate();self.assertFalse(r["eligible"]);self.assertEqual(len(r["missing_criteria"]),3)
    def test_trace_stale_after_mutation(self):
        self.planning();self.review();self.trace();(self.root/"fixture.txt").write_text("changed");r=self.gate();self.assertFalse(r["eligible"]);self.assertEqual(len(r["missing_criteria"]),3)
    def test_review_expiry(self):
        self.planning();self.review();self.trace();now=self.store.clock.now()
        from aserf.domain.delivery import delivery_assessment
        from aserf.infrastructure.continuity_observation import observe_continuity
        p=self.store.view();t=p.task(self.tid);review=p.ref(self.review_ref,self.tid,"review");later=utc(instant(now)+timedelta(hours=25))
        with patch.object(self.store.clock,"now",return_value=later):
            i=self.intent("completion.prepare",{"review_ref":self.review_ref});r=self.store.preview(i);self.assertFalse(r.summary["result_preview"]["eligible"])
    def test_final_without_ready(self):
        self.planning();self.review();self.trace();r=self.finish();self.assertEqual(r["outcome"],"blocked");self.assertEqual(self.store.view().task(self.tid)["state"],"PLANNING")
    def test_final_drift_after_ready(self):
        self.planning();self.review();self.trace();self.assertTrue(self.ready()["eligible"]);(self.root/"fixture.txt").write_text("changed");r=self.finish();self.assertEqual(r["outcome"],"blocked");self.assertEqual(self.store.view().task(self.tid)["state"],"READY_TO_COMPLETE")
    def test_final_changed_head(self):
        self.planning();self.review();self.trace();self.ready();self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","--allow-empty","-qm","Second");self.assertEqual(self.finish()["outcome"],"blocked")
    def test_final_instruction_drift(self):
        self.planning();self.review();self.trace();self.ready();(self.root/"AGENTS.md").write_text("ASERF:ALLOW-PATH fixture.txt\n");self.assertEqual(self.finish()["outcome"],"blocked")
    def test_final_revision_changed(self):
        self.planning();self.review();self.trace();self.ready();self.cp(False);self.assertEqual(self.finish()["outcome"],"blocked")
    def test_terminal_immutable(self):
        self.complete();self.fail_action("completion.finalize",{"review_ref":self.review_ref})
    def test_prepare_preview_drift(self):
        self.planning();self.review();self.trace();i=self.intent("completion.prepare",{"review_ref":self.review_ref});q=self.store.preview(i);(self.root/"fixture.txt").write_text("changed")
        with self.assertRaises(AserfError):self.store.commit(i,Consent(q.digest,True))
    def test_prepublication_source_drift(self):
        self.planning();self.review();self.trace();i=self.intent("completion.prepare",{"review_ref":self.review_ref});q=self.store.preview(i)
        def fail(k):
            if k=="before_publish":(self.root/"fixture.txt").write_text("changed")
        with patch.object(self.store,"_hit",side_effect=fail):
            with self.assertRaises(AserfError):self.store.commit(i,Consent(q.digest,True))
        self.assertEqual(self.store.view().task(self.tid)["state"],"PLANNING");self.assertFalse(self.store.check().consistent)
    def test_review_evidence_current(self):
        self.planning();r=self.review();s=self.store.view().ref(self.delta,self.tid,"changeset")["current_snapshot_ref"]
        q=self.evidence_query([r["review_evidence_ref"]],s);self.assertEqual(q["data"]["valid_refs"],[r["review_evidence_ref"]],q)
    def test_review_evidence_stale(self):
        self.planning();r=self.review();s=self.store.view().ref(self.delta,self.tid,"changeset")["current_snapshot_ref"];(self.root/"fixture.txt").write_text("changed")
        q=self.evidence_query([r["review_evidence_ref"]],s);self.assertEqual(q["data"]["stale_refs"],[r["review_evidence_ref"]],q)
    def test_read_only_query(self):
        self.planning();r=self.review();s=self.store.view().ref(self.delta,self.tid,"changeset")["current_snapshot_ref"];n=self.store.check().transactions;self.evidence_query([r["review_evidence_ref"]],s);self.assertEqual(n,self.store.check().transactions)
    def test_foreign_evidence(self):
        self.planning();r=self.review();self.planning();self.review();s=self.store.view().ref(self.delta,self.tid,"changeset")["current_snapshot_ref"];q=self.evidence_query([r["review_evidence_ref"]],s);self.assertNotEqual(q["status"],"success")
    def test_implementation_synthetic_never_acceptance(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref));result=self.store.execute_prepared(i,r);self.rev=result.task_revision
        self.assertEqual(result.data["check_outcome"],"pass",result.data)
        s=self.evidence_query(result.data["evidence_refs"],ref);self.assertEqual(s["data"]["valid_refs"],result.data["evidence_refs"],s)
        self.ids=["crit-1"];self.review();checks=self.trace();self.assertEqual(checks[0]["outcome"],"not_run");self.assertEqual(self.ready()["outcome"],"blocked")
        (self.root/"fixture.txt").write_text("changed")
        s=self.evidence_query(result.data["evidence_refs"],ref);self.assertEqual(s["data"]["stale_refs"],result.data["evidence_refs"],s)
    def test_pending_blocks_delivery(self):
        self.approved();self.diff();i,r=self.apply("verification.prepare",self.prep_args(self.baseline));self.fail_action("review.record",{"changeset_ref":self.delta,"findings":[]})
    def test_raw_review_denied(self):
        self.planning();r=self.review();record=self.store.view().ref(r["review_ref"],self.tid,"review");before=self.store.check().transactions
        out=self.query("review.record",{"review":record});self.assertNotEqual(out.exit_code,0);self.assertEqual(before,self.store.check().transactions)
    def test_raw_complete_denied(self):
        self.planning();r=self.review();self.trace();ready=self.ready();n=self.store.check().transactions
        q=envelope("task.complete",{"final_snapshot_ref":ready["final_snapshot_ref"],"gate_refs":[]},project_id=self.project.project_id,policy_digest=self.project.policy_digest);q["task_id"]=self.tid;q["expected_task_revision"]=self.rev
        self.assertNotEqual(Service(self.registry).dispatch(q,root=self.root).exit_code,0);self.assertEqual(n,self.store.check().transactions)
    def test_restore_copy_same_head(self):
        self.scoped();self.backup();n=self.store.check().transactions;r=self.restore();self.assertTrue(r["semantic_replay_verified"]);self.assertEqual(r["receipt"]["sequence"],n);self.assertEqual(self.store.check().transactions,n)
    def test_restore_older_head(self):
        self.scoped();self.backup();self.cp();n=self.store.check().transactions;r=self.restore();self.assertLess(r["receipt"]["sequence"],n);self.assertEqual(self.store.check().transactions,n);self.assertFalse(r["live_activation"])
    def test_restore_corrupt_active_preserved(self):
        self.scoped();self.backup();p=next((self.root/".aserf/runtime/commits").glob("*/operation.json"));p.write_bytes(b"corrupt synthetic active");r=self.restore()
        self.assertTrue(r["semantic_replay_verified"]);self.assertEqual(r["active_now"]["status"],"unverifiable");self.assertEqual(p.read_bytes(),b"corrupt synthetic active")
    def test_restore_no_overwrite(self):
        self.scoped();self.backup();self.restore()
        with self.assertRaises(AserfError):preview_restore(self.store,"backup-one","restore-one")
    def test_restore_tamper(self):
        self.scoped();self.backup();self.restore();p=next((self.root/RESTORES/"restore-one/files/.aserf/runtime/commits").glob("*/operation.json"));p.write_bytes(b"changed")
        with self.assertRaises(AserfError):inspect_restore(self.store,"restore-one")
    def test_restore_receipt_tamper(self):
        self.scoped();self.backup();self.restore();(self.root/RESTORES/"restore-one/receipt.json").write_text("{}")
        with self.assertRaises(AserfError):inspect_restore(self.store,"restore-one")
    def test_restore_unexpected_file(self):
        self.scoped();self.backup();self.restore();(self.root/RESTORES/"restore-one/files/unexpected").write_text("synthetic")
        with self.assertRaises(AserfError):inspect_restore(self.store,"restore-one")
    def test_restore_partial_preserved(self):
        self.scoped();self.backup();q=preview_restore(self.store,"backup-one","restore-one")
        def fail(point):
            if point=="fixture_restore_before_receipt":raise RuntimeError("synthetic interruption")
        with patch.object(self.store,"_hit",side_effect=fail):
            with self.assertRaises(RuntimeError):make_restore(self.store,"backup-one","restore-one",q["proposal_digest"],True)
        self.assertTrue((self.root/RESTORES/"restore-one/files").is_dir())
        with self.assertRaises(AserfError):inspect_restore(self.store,"restore-one")
        with self.assertRaises(AserfError):preview_restore(self.store,"backup-one","restore-one")
    def test_restore_confirmation_required(self):
        self.scoped();self.backup();q=preview_restore(self.store,"backup-one","restore-one")
        with self.assertRaises(AserfError):make_restore(self.store,"backup-one","restore-one",q["proposal_digest"],False)
    def test_restore_preview_changed_head(self):
        self.scoped();self.backup();q=preview_restore(self.store,"backup-one","restore-one");self.cp()
        with self.assertRaises(AserfError):make_restore(self.store,"backup-one","restore-one",q["proposal_digest"],True)
    def test_restore_path_escape(self):
        self.scoped();self.backup()
        with self.assertRaises(AserfError):preview_restore(self.store,"backup-one","../outside")
    def test_restore_non_opt_in(self):
        with tempfile.TemporaryDirectory() as d:
            i=ProjectInitializer(self.registry);q=i.preview(Path(d),"No synthetic",["generic"]);p=i.initialize(Path(d),"No synthetic",["generic"],LocalInitConsent(q.proposal_digest,True));s=GovernanceStore(p,self.registry)
            b=backup_preview(s,"backup-one");make_backup(s,"backup-one",b["proposal_digest"],True)
            with self.assertRaises(AserfError):preview_restore(s,"backup-one","restore-one")
    def test_restore_foreign(self):
        self.scoped();self.backup()
        with tempfile.TemporaryDirectory() as d:
            i=ProjectInitializer(self.registry);q=i.preview(Path(d),"Other",["generic"],synthetic=True);p=i.initialize(Path(d),"Other",["generic"],LocalInitConsent(q.proposal_digest,True),synthetic=True)
            shutil.copytree(self.root/ROOT,Path(d)/ROOT)
            with self.assertRaises(AserfError):preview_restore(GovernanceStore(p,self.registry),"backup-one","restore-one")
    def test_migration_same_schema(self):
        self.scoped();self.backup();n=self.store.check().transactions;r=migration_check(self.store,"backup-one","1.0.0");self.assertTrue(r["compatible"]);self.assertFalse(r["transformed"]);self.assertEqual(n,self.store.check().transactions)
    def test_migration_future_major(self):
        self.scoped();self.backup()
        with self.assertRaises(AserfError):migration_check(self.store,"backup-one","2.0.0")
    def test_migration_future_manifest(self):
        self.scoped();self.backup();p=self.root/ROOT/"backup-one/manifest.json";d=json.loads(p.read_bytes());d["schema"]="aserf.local-backup-manifest/v2";d["manifest_digest"]=digest({k:v for k,v in d.items() if k!="manifest_digest"});p.write_bytes(canonical_bytes(d))
        with self.assertRaises(AserfError):migration_check(self.store,"backup-one","1.0.0")
    def test_backup_replay_mutation_blocked(self):
        self.scoped();self.backup();m,_,data=read_copy(self.store,"backup-one",ROOT+"/backup-one");replay=BackupReplay(self.store,data)
        for method in ("commit","_lock","execute_prepared","preview","_commit_locked"):
            with self.subTest(method=method),self.assertRaises(AserfError):getattr(replay,method)()
    def test_restore_noninteractive(self):
        self.scoped();self.backup();r=subprocess.run([sys.executable,"-m","aserf","state","restore-fixture","--root",str(self.root),"--ref","backup-one","--target","restore-one","--apply"],input="",text=True,capture_output=True)
        self.assertEqual(r.returncode,4,r.stdout);self.assertFalse((self.root/RESTORES/"restore-one").exists())
    def test_restore_actual_pty(self):
        import pty,select,time,re
        self.scoped();self.backup();master,slave=pty.openpty()
        proc=subprocess.Popen([sys.executable,"-m","aserf","state","restore-fixture","--root",str(self.root),"--ref","backup-one","--target","restore-one","--apply"],stdin=slave,stderr=slave,stdout=subprocess.PIPE,close_fds=True)
        os.close(slave)
        try:
            data=b"";deadline=time.monotonic()+15
            while time.monotonic()<deadline:
                if select.select([master],[],[],.1)[0]:
                    data+=os.read(master,65536)
                    match=re.search(rb"Type exact confirmation: (CONFIRM sha256:[a-f0-9]{64})",data)
                    if match:os.write(master,match.group(1)+b"\n");break
            out=proc.communicate(timeout=15)[0];self.assertEqual(proc.returncode,0,(out,data));self.assertTrue(json.loads(out)["semantic_replay_verified"])
        finally:
            if proc.poll() is None:proc.kill();proc.communicate()
            os.close(master)
    def test_preview_expiration_conflict(self):
        self.planning();self.review();self.trace();i=self.intent("completion.prepare",{"review_ref":self.review_ref});q=self.store.preview(i);now=self.store.clock.now()
        with patch.object(self.store.clock,"now",return_value=utc(instant(now)+timedelta(hours=25))):
            with self.assertRaises(AserfError):self.store.commit(i,Consent(q.digest,True))
        self.assertEqual(self.store.view().task(self.tid)["state"],"PLANNING")
    def test_completion_actual_pty(self):
        import pty,select,time,re
        self.planning();self.review();self.trace();self.ready();master,slave=pty.openpty()
        proc=subprocess.Popen([sys.executable,"-m","aserf","govern","--root",str(self.root),"--action","completion.finalize","--task-id",self.tid,"--expected-revision",str(self.rev),"--args-json",json.dumps({"review_ref":self.review_ref}),"--apply"],stdin=slave,stderr=slave,stdout=subprocess.PIPE,close_fds=True)
        os.close(slave)
        try:
            data=b"";deadline=time.monotonic()+15
            while time.monotonic()<deadline:
                if select.select([master],[],[],.1)[0]:
                    data+=os.read(master,65536)
                    match=re.search(rb"Type exact confirmation: (CONFIRM sha256:[a-f0-9]{64})",data)
                    if match:os.write(master,match.group(1)+b"\n");break
            out=proc.communicate(timeout=15)[0];self.assertEqual(proc.returncode,0,(out,data));self.assertEqual(json.loads(out)["data"]["outcome"],"completed")
            self.assertEqual(self.store.view().task(self.tid)["state"],"COMPLETED")
        finally:
            if proc.poll() is None:proc.kill();proc.communicate()
            os.close(master)
