"""Synthetic local governance acceptance and adversarial regression tests."""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4
from aserf.application.project import ProjectInitializer, LocalInitConsent
from aserf.application.service import Service, envelope
from aserf.domain.errors import AserfError
from aserf.domain.jsoncodec import loads, canonical_bytes, digest_bytes, subject_digest
from aserf.infrastructure.resources import ContractRegistry
from aserf.infrastructure.governance_store import GovernanceStore, Consent
from aserf.infrastructure.state import FilesystemState, COMMITS

class Clock:
    value="2026-12-20T18:30:00Z"
    def now(self):return self.value

class Crash(RuntimeError):pass

class GovernanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.root=Path(temp.name)
        self.file=self.root/"Example.cs";self.file.write_text("// synthetic fixture\n")
        self.clock=Clock();i=ProjectInitializer(self.registry,self.clock);q=i.preview(self.root,"Synthetic",["generic"])
        self.project=i.initialize(self.root,"Synthetic",["generic"],LocalInitConsent(q.proposal_digest,True))
        self.store=GovernanceStore(self.project,self.registry,self.clock);self.tid=None;self.rev=None
    def intent(self,action,args,**overrides):
        key="req-"+uuid4().hex
        return {"action":action,"project_id":self.project.project_id,"task_id":self.tid,"expected_revision":self.rev,
                "request_id":key,"correlation_id":key,"policy_digest":self.project.policy_digest,"args":args,**overrides}
    def apply(self,action,args,**overrides):
        i=self.intent(action,args,**overrides);q=self.store.preview(i);r=self.store.commit(i,Consent(q.digest,True))
        self.rev=r.task_revision
        if action=="task.create":self.tid=r.data["task_id"]
        return r.data
    def fail(self,action,args,code=None,**overrides):
        before=self.store.check().transactions
        with self.assertRaises(AserfError) as e:self.apply(action,args,**overrides)
        if code:self.assertEqual(e.exception.code,code,str(e.exception))
        self.assertEqual(self.store.check().transactions,before)
    def create(self,mode="IMPLEMENT",risk="R1"):
        return self.apply("task.create",{"title":"Synthetic task","intent":"Document a synthetic change","mode":mode,"risk":risk},task_id=None,expected_revision=None)
    def transition(self,state):return self.apply("task.transition",{"target_state":state,"reason":"Synthetic transition"})
    def scope_args(self,**kw):
        return {"allowed_paths":["Example.cs"],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state","mutate_application"],"classification_limit":"INTERNAL","instructions_reviewed":True,**kw}
    def scope(self,**kw):return self.apply("scope.set",self.scope_args(**kw))
    def req_args(self,**kw):return {"kind":"functional","priority":"P0","statement":"Provide a synthetic requirement","acceptance_criteria":[{"criterion_id":"crit-1","statement":"A planned check must provide evidence","required":True,"evidence_kind":"test"}],**kw}
    def requirement(self,**kw):return self.apply("requirement.upsert",self.req_args(**kw))
    def plan_args(self,ref,**kw):return {"steps":[{"step_id":"step-1","title":"Synthetic step","depends_on":[],"affected_paths":["Example.cs"],"requirement_refs":[ref],"verification_ids":["crit-1"]}],"verification_ids":["crit-1"],"rollback":"No application change performed",**kw}
    def planning(self,mode="IMPLEMENT",risk="R1",**scope):
        self.create(mode,risk);self.transition("DISCOVERY");self.scope(**scope);self.transition("PLANNING")
        return self.requirement()["requirement_ref"]
    def awaiting(self,**kw):
        r=self.planning(**kw);self.apply("plan.draft",self.plan_args(r));self.transition("AWAITING_APPROVAL");return r
    def grant(self):return self.apply("approval.grant",{"expires_in_hours":1})
    def policy_args(self,**kw):
        return {"operation":"read_workspace","paths":["Example.cs"],"risk":"R0","network_required":False,"classification":"INTERNAL",**kw}
    def query(self,tool,args):
        r=envelope(tool,args,project_id=self.project.project_id,policy_digest=self.project.policy_digest);r["task_id"]=self.tid
        return Service(self.registry).dispatch(r,root=self.root)
    def test_happy_path_governance_only(self):
        self.awaiting();a=self.grant();self.transition("APPROVED");self.transition("IMPLEMENTING")
        self.assertEqual(self.rev,10);self.assertEqual(self.store.view().task(self.tid)["state"],"IMPLEMENTING")
        self.assertEqual(self.store.view().ref(a["approval_ref"],self.tid)["status"],"granted")
        self.assertEqual(self.apply("policy.record",self.policy_args(operation="mutate_application"))["decision"],"deny")
        self.fail("task.transition",{"target_state":"VERIFYING","reason":"No runner"},"CAPABILITY_UNAVAILABLE")
        self.assertTrue(self.store.check().consistent);self.assertEqual(self.file.read_text(),"// synthetic fixture\n")
    def test_wrong_edge(self):
        self.create();self.fail("task.transition",{"target_state":"APPROVED","reason":"skip"},"INVALID_TRANSITION")
    def test_missing_scope(self):
        self.create();self.transition("DISCOVERY");self.fail("task.transition",{"target_state":"PLANNING","reason":"skip"},"SCOPE_DRIFT")
    def test_plan_only_scope_denied(self):
        self.create("PLAN_ONLY");self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(),"MODE_MUTATION_DENIED")
    def test_plan_only_completion_deferred(self):
        r=self.planning("PLAN_ONLY",allowed_operations=["read_workspace","write_aserf_state"])
        self.apply("plan.draft",self.plan_args(r));self.fail("task.transition",{"target_state":"READY_TO_COMPLETE","reason":"no evidence"},"CAPABILITY_UNAVAILABLE")
    def test_sensitive_path(self):
        (self.root/".env").write_text("SYNTHETIC_SECRET_SENTINEL")
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(allowed_paths=[".env"]),"POLICY_PATH_DENIED")
    def test_explicit_deny_precedence(self):
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(denied_paths=["*.cs"]),"POLICY_PATH_DENIED")
    def test_symlink(self):
        try:(self.root/"link.cs").symlink_to(self.file)
        except OSError:self.skipTest("Symlink not available")
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(allowed_paths=["link.cs"]))
    def test_scope_attestation(self):
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(instructions_reviewed=False),"MODE_MUTATION_DENIED")
    def test_unknown_scope_op(self):
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(allowed_operations=["deploy"]),"MODE_MUTATION_DENIED")
    def test_classification(self):
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(classification_limit="CONFIDENTIAL"),"DATA_CLASSIFICATION_DENIED")
    def test_stale_revision(self):
        self.create();self.transition("DISCOVERY");self.fail("scope.set",self.scope_args(), "REVISION_CONFLICT",expected_revision=1)
    def test_cross_project(self):
        self.create();self.fail("task.cancel",{"reason":"foreign"},"POLICY_PROJECT_MISMATCH",project_id=str(uuid4()))
    def test_foreign_task(self):
        self.create();self.fail("task.cancel",{"reason":"foreign"},"POLICY_PROJECT_MISMATCH",task_id=str(uuid4()))
    def test_unauthorized_fields(self):
        self.create();self.fail("task.cancel",{"reason":"forged","actor":{"kind":"human-local","ref":"admin"}},"INVALID_SCHEMA")
    def test_preview_consent_and_no_writes(self):
        i=self.intent("task.create",{"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"})
        q=self.store.preview(i);self.assertEqual(self.store.check().transactions,0)
        with self.assertRaises(AserfError):self.store.commit(i,Consent(q.digest,False))
        with self.assertRaises(AserfError):self.store.commit(i,Consent("wrong",True))
        self.assertEqual(self.store.check().transactions,0)
    def test_replay_exact_intent(self):
        i=self.intent("task.create",{"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"});q=self.store.preview(i)
        a=self.store.commit(i,Consent(q.digest,True));b=self.store.commit(i,Consent(q.digest,True))
        self.assertEqual(a.data,b.data);self.assertTrue(b.replayed);self.assertTrue(self.store.preview(i).replay)
        i["args"]["title"]="changed"
        with self.assertRaises(AserfError):self.store.preview(i)
        self.assertEqual(self.store.check().transactions,1)
    def test_snapshot_preview_drift(self):
        self.create();self.transition("DISCOVERY");i=self.intent("scope.set",self.scope_args());q=self.store.preview(i)
        self.file.write_text("changed")
        with self.assertRaises(AserfError) as e:self.store.commit(i,Consent(q.digest,True))
        self.assertEqual(e.exception.exit_code,5);self.assertEqual(self.store.check().transactions,2)
    def test_snapshot_later_drift(self):
        self.awaiting();self.grant();self.file.write_text("changed")
        self.fail("task.transition",{"target_state":"APPROVED","reason":"drift"},"SCOPE_DRIFT")
    def test_deleted_file_policy_deny_persists(self):
        self.awaiting();self.grant();self.file.unlink()
        result=self.apply("policy.record",self.policy_args());self.assertEqual(result["decision"],"deny");self.assertIn("SCOPE_DRIFT",result["reason_codes"])
    def test_expired_approval(self):
        self.awaiting();self.grant();self.clock.value="2026-12-20T19:30:00Z"
        self.fail("task.transition",{"target_state":"APPROVED","reason":"expired"},"APPROVAL_STALE")
    def test_missing_approval(self):
        self.awaiting();self.fail("task.transition",{"target_state":"APPROVED","reason":"missing"},"APPROVAL_MISSING")
    def test_revoked_approval(self):
        self.awaiting();a=self.grant();self.apply("approval.revoke",{"approval_ref":a["approval_ref"],"reason":"withdrawn"})
        self.fail("task.transition",{"target_state":"APPROVED","reason":"revoked"},"APPROVAL_REVOKED")
    def test_denial_supersedes(self):
        self.awaiting();self.grant();self.apply("approval.deny",{"expires_in_hours":1})
        self.fail("task.transition",{"target_state":"APPROVED","reason":"denied"},"APPROVAL_MISSING")
    def test_replan_invalidates_approval(self):
        ref=self.awaiting();self.grant();self.transition("PLANNING")
        self.apply("plan.draft",self.plan_args(ref,rollback="new rollback"));self.transition("AWAITING_APPROVAL")
        self.fail("task.transition",{"target_state":"APPROVED","reason":"old approval"},"APPROVAL_STALE")
    def test_high_risk_authority_unavailable(self):
        self.awaiting(risk="R3");self.fail("approval.grant",{"expires_in_hours":1},"AUTHORITY_UNVERIFIED")
    def test_risk_cannot_decrease(self):
        self.create();self.transition("DISCOVERY");self.scope();self.scope(allowed_operations=["read_workspace"])
        self.assertEqual(self.store.view().task(self.tid)["risk"],"R2")
    def test_plan_missing_coverage(self):
        ref=self.planning();args=self.plan_args(ref);args["steps"][0]["requirement_refs"]=[]
        self.fail("plan.draft",args,"INVALID_SCHEMA")
    def test_plan_outside_scope(self):
        ref=self.planning();args=self.plan_args(ref);args["steps"][0]["affected_paths"]=["elsewhere.cs"]
        self.fail("plan.draft",args,"POLICY_PATH_DENIED")
    def test_plan_cycle(self):
        ref=self.planning();args=self.plan_args(ref);a=args["steps"][0];a["depends_on"]=["step-2"];b=copy.deepcopy(a);b["step_id"]="step-2";b["depends_on"]=["step-1"];args["steps"].append(b)
        self.fail("plan.draft",args,"INVALID_SCHEMA")
    def test_foreign_requirement(self):
        ref=self.planning();self.create();self.transition("DISCOVERY");self.scope();self.transition("PLANNING");self.requirement()
        self.fail("plan.draft",self.plan_args(ref),"INVALID_SCHEMA")
    def test_requirement_revision_invalidates_plan(self):
        ref=self.planning();self.apply("plan.draft",self.plan_args(ref));self.requirement(requirement_ref=ref,statement="changed")
        self.assertIsNone(self.store.view().task(self.tid)["plan_ref"])
        self.fail("task.transition",{"target_state":"AWAITING_APPROVAL","reason":"missing plan"},"INVALID_SCHEMA")
    def test_decision_proposed_only(self):
        self.planning();d=self.apply("decision.record",{"question":"Choose approach","alternatives":["A","B"],"rationale":"synthetic tradeoff","selected_option":"A"})
        self.assertEqual(self.store.view().ref(d["decision_ref"],self.tid)["status"],"proposed")
    def test_pause_incomplete_only(self):
        self.create();self.transition("DISCOVERY")
        self.fail("task.pause",{"reason":"pending","incomplete":False},"INVALID_SCHEMA")
        r=self.apply("task.pause",{"reason":"pending","incomplete":True});self.assertIsNone(r["checkpoint_ref"])
        self.fail("task.transition",{"target_state":"DISCOVERY","reason":"resume"},"CAPABILITY_UNAVAILABLE")
    def test_cancel_terminal(self):
        self.create();self.apply("task.cancel",{"reason":"explicit cancellation"})
        self.fail("task.transition",{"target_state":"DISCOVERY","reason":"restart"},"MODE_MUTATION_DENIED")
    def test_policy_denials(self):
        self.awaiting();self.grant()
        for args,code in [(self.policy_args(network_required=True),"NETWORK_DISABLED"),(self.policy_args(classification="RESTRICTED"),"DATA_CLASSIFICATION_DENIED"),(self.policy_args(paths=["elsewhere.cs"]),"POLICY_PATH_DENIED"),(self.policy_args(operation="deploy"),"MODE_MUTATION_DENIED"),(self.policy_args(operation="unknown"),"MODE_MUTATION_DENIED")]:
            with self.subTest(code=code):
                r=self.apply("policy.record",args);self.assertEqual(r["decision"],"deny");self.assertIn(code,r["reason_codes"])
    def test_policy_approval_required_then_allow_assessment(self):
        self.awaiting();r=self.apply("policy.record",self.policy_args());self.assertEqual(r["decision"],"approval_required")
        self.grant();r=self.apply("policy.record",self.policy_args());self.assertEqual(r["decision"],"allow")
        self.assertEqual(self.store.view().ref(r["decision_ref"],self.tid)["schema"],"aserf.policy-decision/v1")
    def test_native_command_denied(self):
        self.awaiting();self.grant();r=self.apply("policy.record",self.policy_args(operation="native_verification",command_id="dotnet-test"));self.assertEqual(r["decision"],"deny");self.assertIn("COMMAND_UNKNOWN",r["reason_codes"])
    def test_query_readonly(self):
        self.create();before=self.store.check().transactions
        r=self.query("task.get",{});self.assertEqual(r.exit_code,0,r.as_dict())
        self.assertEqual(r.as_dict()["data"]["state"],"CREATED");self.assertEqual(self.store.check().transactions,before)
    def test_query_risk_and_policy(self):
        self.create();self.transition("DISCOVERY");self.scope()
        before=self.store.check().transactions
        risk=self.query("risk.assess",{"operation":"mutate_application","paths":["Example.cs"]})
        self.assertEqual(risk.exit_code,0,risk.as_dict());self.assertEqual(risk.as_dict()["data"]["risk"],"R2")
        policy=self.query("policy.evaluate",self.policy_args(network_required=True))
        self.assertEqual(policy.exit_code,0,policy.as_dict());self.assertEqual(policy.as_dict()["data"]["decision"],"deny")
        self.assertEqual(self.store.check().transactions,before)
    def test_raw_catalog_task_creation_blocked(self):
        r=envelope("task.create",{"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"},project_id=self.project.project_id,policy_digest=self.project.policy_digest,dry_run=False)
        r["actor"]={"kind":"human-local","ref":"claimed-admin"}
        result=Service(self.registry).dispatch(r,root=self.root)
        self.assertEqual(result.exit_code,6,result.as_dict());self.assertEqual(self.store.check().transactions,0)
    def test_two_previews_conflict(self):
        self.create();i=self.intent("task.transition",{"target_state":"DISCOVERY","reason":"first"});q=self.store.preview(i)
        j=self.intent("task.transition",{"target_state":"DISCOVERY","reason":"second"});r=self.store.preview(j)
        self.store.commit(i,Consent(q.digest,True))
        with self.assertRaises(AserfError) as e:self.store.commit(j,Consent(r.digest,True))
        self.assertEqual(e.exception.exit_code,5);self.assertEqual(self.store.check().transactions,2)
    @unittest.skipUnless(os.name=="posix","POSIX terminal fixture")
    def test_cli_interactive_exact_confirmation(self):
        import pty,select,time
        args=[sys.executable,"-m","aserf","govern","--root",str(self.root),"--action","task.create","--request-id","pty-fixture","--args-json",json.dumps({"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"})]
        p=subprocess.run(args+["--dry-run"],capture_output=True,text=True,timeout=20);self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        digest=json.loads(p.stdout)["proposal_digest"];master,slave=pty.openpty();proc=None
        try:
            proc=subprocess.Popen(args+["--apply"],stdin=slave,stderr=slave,stdout=subprocess.PIPE)
            os.close(slave);slave=-1;prompt=b"";deadline=time.monotonic()+10
            while b"Type exact confirmation: CONFIRM " not in prompt and time.monotonic()<deadline:
                ready,_,_=select.select([master],[],[],0.2)
                if ready:prompt+=os.read(master,4096)
            self.assertIn(b"Type exact confirmation: CONFIRM ",prompt)
            os.write(master,("CONFIRM "+digest+"\n").encode());out,_=proc.communicate(timeout=10)
            self.assertEqual(proc.returncode,0,out);self.assertEqual(json.loads(out)["task_revision"],1)
            self.assertEqual(self.store.check().transactions,1)
        finally:
            if proc is not None and proc.poll() is None:proc.kill();proc.wait()
            if slave>=0:os.close(slave)
            os.close(master)
    def test_journal_semantic_tamper(self):
        self.create();d=next((self.root/COMMITS).iterdir());f=d/"record-00.json";r=loads(f.read_bytes());r["state"]="APPROVED";raw=canonical_bytes(r);f.write_bytes(raw)
        m=d/"manifest.json";tx=loads(m.read_bytes());entry=tx["record_entries"][1];entry["digest"]=digest_bytes(raw);entry["size_bytes"]=len(raw);tx["commit_digest"]=subject_digest(tx,"commit_digest");m.write_bytes(canonical_bytes(tx))
        self.assertFalse(self.store.check().consistent)
        with self.assertRaises(AserfError):self.store.view()
    def test_legacy_prefix(self):
        tid=str(uuid4());now=self.clock.now();draft={"schema":"aserf.task/v1","schema_version":"1.0.0","project_id":self.project.project_id,"record_id":"draft-legacy","revision":1,"created_at":now,"actor":{"kind":"system","ref":"fixture"},"task_id":tid,"title":"Legacy","intent":"Fixture","mode":"PLAN_ONLY","risk":"R1","state":"CREATED","scope_ref":None,"plan_ref":None,"updated_at":now}
        FilesystemState(self.project,self.registry,self.clock).commit_draft(draft,request_id="legacy-req",expected_revision=None,correlation_id="legacy-corr")
        self.tid=tid;self.rev=1;self.transition("DISCOVERY");self.assertTrue(self.store.check().consistent);self.assertEqual(self.store.check().transactions,2)
        self.assertFalse(FilesystemState(self.project,self.registry,self.clock).check().consistent)
    def test_interruption_prepublication(self):
        def hit(p):
            if p=="before_publish":raise Crash()
        i=self.intent("task.create",{"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"});q=self.store.preview(i)
        with self.assertRaises(Crash):GovernanceStore(self.project,self.registry,self.clock,failure_hook=hit).commit(i,Consent(q.digest,True))
        r=self.store.check();self.assertFalse(r.consistent);self.assertEqual(r.transactions,0);self.assertEqual(r.pending_stages,1)
    def test_interruption_postpublication_replay(self):
        def hit(p):
            if p=="after_publish":raise Crash()
        i=self.intent("task.create",{"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"});q=self.store.preview(i)
        with self.assertRaises(Crash):GovernanceStore(self.project,self.registry,self.clock,failure_hook=hit).commit(i,Consent(q.digest,True))
        self.assertTrue(self.store.commit(i,Consent(q.digest,True)).replayed);self.assertEqual(self.store.check().transactions,1)
    def test_cli_noninteractive_blocks_apply(self):
        args=[sys.executable,"-m","aserf","govern","--root",str(self.root),"--action","task.create","--args-json",json.dumps({"title":"test","intent":"synthetic","mode":"PLAN_ONLY","risk":"R1"})]
        p=subprocess.run(args+["--dry-run"],capture_output=True,text=True,timeout=20);self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        p=subprocess.run(args+["--apply"],input="CONFIRM fake\n",capture_output=True,text=True,timeout=20);self.assertEqual(p.returncode,4,p.stdout+p.stderr)
        self.assertEqual(self.store.check().transactions,0)
if __name__=="__main__":unittest.main()
