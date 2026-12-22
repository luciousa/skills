"""Phase 6B closed native application verification and scope negative tests."""
import os, subprocess, tempfile, unittest, json
from pathlib import Path
from uuid import uuid4
from unittest.mock import patch
from aserf.domain.errors import AserfError
from aserf.domain.synthetic_application import COMMAND, PATH, ORIGINAL, CORRECTED
from aserf.infrastructure.application_fixture import root_assessment,observe_application
from aserf.infrastructure.application_runner import application_binding,execute_application
from aserf.infrastructure.filesystem import PathGuard
from aserf.infrastructure.resources import ContractRegistry
from aserf.application.project import ProjectInitializer,LocalInitConsent
from aserf.infrastructure.governance_store import GovernanceStore,Consent
from aserf.application.verification_service import inspect_local
from aserf.application.service import Service,envelope
from aserf.domain.jsoncodec import digest

class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.file=self.root/PATH;self.file.write_bytes(ORIGINAL)
        self.git("init","-q","--object-format=sha1")
        self.git("add",PATH);self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Original defective fixture")
        self.tid=self.rev=None
    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.root),"-c","core.hooksPath=/dev/null",*args],stderr=subprocess.PIPE,
            env={**os.environ,"GIT_CONFIG_GLOBAL":"/dev/null","GIT_CONFIG_SYSTEM":"/dev/null","GIT_TERMINAL_PROMPT":"0"})
    def init(self,**kwargs):
        ini=ProjectInitializer(self.registry)
        q=ini.preview(self.root,"Closed fixture",["generic"],**kwargs)
        self.project=ini.initialize(self.root,"Closed fixture",["generic"],LocalInitConsent(q.proposal_digest,True),**kwargs)
        self.store=GovernanceStore(self.project,self.registry)
    def assess(self):return root_assessment(PathGuard(self.root))
    def intent(self,action,args,**kw):
        key="req-"+uuid4().hex
        return {"action":action,"args":args,"project_id":self.project.project_id,"policy_digest":self.project.policy_digest,
                "task_id":self.tid,"expected_revision":self.rev,"request_id":key,"correlation_id":key,**kw}
    def apply(self,action,args,**kw):
        i=self.intent(action,args,**kw);p=self.store.preview(i);r=self.store.commit(i,Consent(p.digest,True));self.rev=r.task_revision
        if action=="task.create":self.tid=r.data["task_id"]
        return i,r
    def transition(self,target):return self.apply("task.transition",{"target_state":target,"reason":"Synthetic fixture"})
    def scoped(self,mode="IMPLEMENT",native=True,paths=None):
        self.apply("task.create",{"title":"Synthetic application","intent":"Bounded native fixture test","mode":mode,"risk":"R1"},task_id=None,expected_revision=None)
        self.transition("DISCOVERY")
        self.apply("scope.set",{"allowed_paths":paths or [PATH],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state"]+(["native_verification"] if native else []),
                                "classification_limit":"INTERNAL","instructions_reviewed":True})
        self.transition("PLANNING")
    def approved(self,**kw):
        self.scoped(**kw)
        _,r=self.apply("requirement.upsert",{"kind":"functional","statement":"Fixture total uses multiplication","priority":"P0","acceptance_criteria":[{"criterion_id":"crit-1","statement":"Native tests required","required":True,"evidence_kind":"test"}]})
        self.apply("plan.draft",{"steps":[{"step_id":"step-1","title":"Verify fixture","depends_on":[],"affected_paths":[PATH],"requirement_refs":[r.data["requirement_ref"]],"verification_ids":["crit-1"]}],"verification_ids":["crit-1"],"rollback":"No runtime source edits"})
        self.transition("AWAITING_APPROVAL");self.apply("approval.grant",{"expires_in_hours":1});self.transition("APPROVED")
    def prep(self):
        return {"command_id":COMMAND,"args":{},"timeout_seconds":5,"baseline_ref":self.apply("repo.capture",{})[1].data["snapshot_ref"]}
    def execute(self):
        initial=self.file.read_bytes();index=(self.root/".git/index").read_bytes();head=self.git("rev-parse","HEAD")
        i,r=self.apply("verification.prepare",self.prep())
        self.assertEqual(r.data["application"]["working_digest"],self.assess()["working_digest"])
        self.assertEqual(self.store.view().ref(r.data["invocation_ref"],self.tid,"invocation")["status"],"pending")
        result=self.store.execute_prepared(i,r);self.rev=result.task_revision
        self.assertEqual(initial,self.file.read_bytes());self.assertEqual(index,(self.root/".git/index").read_bytes());self.assertEqual(head,self.git("rev-parse","HEAD"))
        self.assertTrue(self.store.check().consistent)
        run=self.store.view().ref(result.data["run_ref"],self.tid,"verification-run")
        self.assertEqual(run["command_id"],COMMAND);self.assertTrue(result.data["closed_fixture_native_check"]);self.assertFalse(result.data["application_verified"])
        return result
    def deny(self,args):
        n=self.store.check().transactions
        with self.assertRaises(AserfError):self.apply("verification.prepare",args)
        self.assertEqual(n,self.store.check().transactions)
    def test_original_assessment(self):self.assertEqual(self.assess()["scope_status"],"unchanged-closed-fixture")
    def test_corrected_assessment(self):
        self.file.write_bytes(CORRECTED);self.assertEqual(self.assess()["scope_status"],"accepted-closed-fixture")
    def test_added_path(self):
        (self.root/"extra.txt").write_text("never read")
        with self.assertRaises(AserfError):self.assess()
    def test_ignored_path(self):
        (self.root/".git/info/exclude").write_text("hidden.txt\n");(self.root/"hidden.txt").write_text("never read")
        with self.assertRaises(AserfError):self.assess()
    def test_deleted(self):
        self.file.unlink()
        with self.assertRaises(AserfError):self.assess()
    def test_rename(self):
        self.file.rename(self.root/"renamed.py")
        with self.assertRaises(AserfError):self.assess()
    def test_symlink(self):
        self.file.unlink();self.file.symlink_to("/etc/passwd")
        with self.assertRaises(AserfError):self.assess()
    def test_hardlink(self):
        os.link(self.file,self.root/"copy.py")
        with self.assertRaises(AserfError):self.assess()
    def test_mode(self):
        self.file.chmod(0o755)
        with self.assertRaises(AserfError):self.assess()
    def test_arbitrary_source(self):
        self.file.write_bytes(b"import os\n")
        with self.assertRaises(AserfError):self.assess()
    def test_staged_correction(self):
        self.file.write_bytes(CORRECTED);self.git("add",PATH)
        with self.assertRaises(AserfError):self.assess()
    def test_changed_head_tree(self):
        self.file.write_bytes(CORRECTED);self.git("add",PATH);self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Unexpected commit")
        with self.assertRaises(AserfError):self.assess()
    def test_corrupt_head_object(self):
        h=self.git("rev-parse","HEAD").decode().strip();obj=self.root/".git/objects"/h[:2]/h[2:];obj.chmod(0o600);obj.write_bytes(b"bad")
        with self.assertRaises(AserfError):self.assess()
    def test_git_indirection(self):
        (self.root/".git/commondir").write_text("/tmp\n")
        with self.assertRaises(AserfError):self.assess()
    def test_separate_opt_in(self):
        self.init(synthetic_application=True);self.assertEqual(self.project.policy["allowed_command_ids"],[COMMAND])
    def test_opt_in_denies_extra_before_write(self):
        (self.root/"extra.txt").touch()
        with self.assertRaises(AserfError):self.init(synthetic_application=True)
        self.assertFalse((self.root/".aserf").exists())
    def test_mutually_exclusive(self):
        with self.assertRaises(AserfError):self.init(synthetic_application=True,synthetic=True)
    def test_wrong_policy(self):
        self.init(synthetic=True);self.approved();self.deny(self.prep())
    def test_no_approval(self):
        self.init(synthetic_application=True);self.scoped();self.deny(self.prep())
    def test_plan_only_denied(self):
        self.init(synthetic_application=True);self.scoped(mode="PLAN_ONLY",native=False);self.deny(self.prep())
    def test_approval_revoked(self):
        self.init(synthetic_application=True);self.approved()
        a=self.store.view().latest(self.tid,"approval");self.apply("approval.revoke",{"approval_ref":a["record_id"],"reason":"Fixture"})
        self.deny(self.prep())
    def test_unknown_args_denied(self):
        self.init(synthetic_application=True);self.approved();args=self.prep();args["args"]={"source":"arbitrary"};self.deny(args)
    def test_prelaunch_state_drift(self):
        self.file.write_bytes(CORRECTED);self.init(synthetic_application=True);self.approved()
        i,r=self.apply("verification.prepare",self.prep());(self.root/"extra.txt").touch()
        with patch("aserf.infrastructure.application_runner.execute_application") as run:
            result=self.store.execute_prepared(i,r);run.assert_not_called()
        self.assertEqual(result.data["execution_status"],"conflict")
        self.assertFalse(result.data["isolation_verified"])
    def test_postcheck_drift(self):
        self.file.write_bytes(CORRECTED);self.init(synthetic_application=True);self.approved()
        i,r=self.apply("verification.prepare",self.prep())
        original=execute_application
        def run(*args):
            result=original(*args);(self.root/"extra.txt").touch();return result
        with patch("aserf.infrastructure.application_runner.execute_application",side_effect=run):
            result=self.store.execute_prepared(i,r)
        self.assertEqual(result.data["execution_status"],"conflict")
        self.assertFalse(result.data["isolation_verified"])
    def test_preview_drift(self):
        self.file.write_bytes(CORRECTED);self.init(synthetic_application=True);self.approved();i=self.intent("verification.prepare",self.prep());q=self.store.preview(i)
        (self.root/"extra.txt").touch()
        with self.assertRaises(AserfError):self.store.commit(i,Consent(q.digest,True))
    def test_actual_native_fail(self):
        self.init(synthetic_application=True);self.approved();r=self.execute()
        self.assertEqual(r.data["check_outcome"],"fail");self.assertTrue(r.data["isolation_verified"])
    def test_actual_native_pass(self):
        self.file.write_bytes(CORRECTED);self.init(synthetic_application=True);self.approved();r=self.execute()
        self.assertEqual(r.data["check_outcome"],"pass");self.assertTrue(r.data["isolation_verified"])
        plan=self.store.view().task(self.tid)["plan_ref"]
        req=envelope("verify.status",{"plan_ref":plan},project_id=self.project.project_id,policy_digest=self.project.policy_digest)
        req["task_id"]=self.tid
        status=Service(self.registry).dispatch(req,root=self.root)
        self.assertEqual(status.as_dict()["data"]["aggregate_outcome"],"not_run")
    def test_native_receipt_stale_on_mode_drift(self):
        self.file.write_bytes(CORRECTED);self.init(synthetic_application=True);self.approved();r=self.execute()
        args={"ref":r.data["run_ref"]}
        current=inspect_local(self.project,self.registry,"synthetic-application-run",self.tid,args)
        self.assertEqual(current["validation"]["status"],"current")
        self.file.chmod(0o755)
        stale=inspect_local(self.project,self.registry,"synthetic-application-run",self.tid,args)
        self.assertEqual(stale["validation"]["status"],"stale")
        ev=r.data["evidence_refs"][0];snapshot=current["run"]["snapshot_ref"]
        req=envelope("evidence.validate",{"evidence_refs":[ev],"snapshot_ref":snapshot},project_id=self.project.project_id,policy_digest=self.project.policy_digest)
        req["task_id"]=self.tid
        result=Service(self.registry).dispatch(req,root=self.root).as_dict()
        self.assertEqual(result["data"]["stale_refs"],[ev])
    def test_inspect_read_only(self):
        self.file.write_bytes(CORRECTED);self.init(synthetic_application=True);self.scoped()
        before=self.store.check().transactions
        r=inspect_local(self.project,self.registry,"synthetic-application",self.tid,{})
        self.assertFalse(r["authority"]);self.assertEqual(r["assessment"]["scope_status"],"accepted-closed-fixture")
        self.assertEqual(before,self.store.check().transactions)
    def test_abandon_and_no_retry(self):
        self.init(synthetic_application=True);self.approved();i,r=self.apply("verification.prepare",self.prep())
        _,result=self.apply("verification.abandon",{"invocation_ref":r.data["invocation_ref"]})
        self.assertEqual(result.data["check_outcome"],"unknown")
        self.assertEqual(result.data["command_id"],COMMAND)
        with self.assertRaises(AserfError):self.store.execute_prepared(i,r)
    def test_worker_binding_mismatch(self):
        b=application_binding();self.assertIsNotNone(b);b["worker_digest"]=digest("forged")
        self.assertEqual(execute_application("corrected",5,b)["execution_status"],"blocked")
    def test_unavailable_isolation(self):self.assertEqual(execute_application("corrected",5,None)["check_outcome"],"not_run")
if __name__=="__main__":unittest.main()
