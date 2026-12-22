"""Consolidated Phase 6 closed fixture application delivery acceptance tests."""
import os,subprocess,tempfile,unittest
from pathlib import Path
from uuid import uuid4
from datetime import datetime,timezone,timedelta
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from aserf.domain.errors import AserfError
from aserf.domain.synthetic_application import PATH,ORIGINAL,CORRECTED
from aserf.domain.fixture_delivery import CONTRACT,CRITERIA
from aserf.domain.jsoncodec import canonical_bytes
from aserf.application.project import ProjectInitializer,LocalInitConsent
from aserf.infrastructure.governance_store import GovernanceStore,Consent
from aserf.infrastructure.resources import ContractRegistry
from aserf.infrastructure.fixture_execution import execute,inspect
from aserf.domain.governance import utc

class ClosedDelivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.source=self.root/PATH;self.source.write_bytes(ORIGINAL)
        self.git("init","-q","--object-format=sha1");self.git("add",PATH);self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Original fixture")
        self.keys={r:Ed25519PrivateKey.generate() for r in ("approver","reviewer")}
        self.encoded={r+"_key":k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex() for r,k in self.keys.items()}
        init=ProjectInitializer(self.registry);q=init.preview(self.root,"Closed delivery",["generic"],synthetic_application=True)
        self.project=init.initialize(self.root,"Closed delivery",["generic"],LocalInitConsent(q.proposal_digest,True),synthetic_application=True)
        self.store=GovernanceStore(self.project,self.registry);self.tid=self.rev=None
    def git(self,*args):
        return subprocess.check_output(["git","-C",str(self.root),"-c","core.hooksPath=/dev/null",*args],env={**os.environ,"GIT_CONFIG_GLOBAL":"/dev/null","GIT_CONFIG_SYSTEM":"/dev/null","GIT_TERMINAL_PROMPT":"0"},stderr=subprocess.PIPE)
    def intent(self,a,args):
        k="fixture-"+uuid4().hex
        return {"action":a,"args":args,"request_id":k,"correlation_id":k,"project_id":self.project.project_id,"task_id":self.tid,"expected_revision":self.rev,"policy_digest":self.project.policy_digest}
    def apply(self,a,args=None,effect=True):
        i=self.intent(a,args or {});q=self.store.preview(i);r=self.store.commit(i,Consent(q.digest,True));self.rev=r.task_revision
        if a=="task.create":self.tid=r.data["task_id"]
        if effect and a in ("fixture.mutate","fixture.verify"):
            r=execute(self.store,i,r);self.rev=r.task_revision
        return i,r
    def transition(self,x):self.apply("task.transition",{"target_state":x,"reason":"Synthetic test"})
    def plan(self,mode="IMPLEMENT",risk="R2",native=True):
        self.apply("task.create",{"title":"Closed fixture","intent":"Deliver exact synthetic fix","mode":mode,"risk":risk});self.transition("DISCOVERY")
        ops=["read_workspace","write_aserf_state"]+(["mutate_application","native_verification"] if native else [])
        self.apply("scope.set",{"allowed_paths":[PATH],"denied_paths":[],"allowed_operations":ops,"classification_limit":"INTERNAL","instructions_reviewed":True})
        self.transition("PLANNING")
        c=[{"criterion_id":"criterion-"+x,"statement":v,"evidence_kind":x,"required":True} for x,v in CRITERIA.items()]
        _,r=self.apply("requirement.upsert",{"kind":"functional","statement":CONTRACT,"priority":"P0","acceptance_criteria":c})
        ids=[x["criterion_id"] for x in c]
        self.apply("plan.draft",{"steps":[{"step_id":"fixture-step","title":"Deliver known fixture correction","affected_paths":[PATH],"depends_on":[],"requirement_refs":[r.data["requirement_ref"]],"verification_ids":ids}],"verification_ids":ids,"rollback":"Preserve displaced source; no automatic retry."})
        if mode=="IMPLEMENT":
            self.transition("AWAITING_APPROVAL");self.apply("approval.grant",{"expires_in_hours":1});self.transition("APPROVED")
    def enroll(self):self.apply("fixture.enroll",self.encoded)
    def signed(self,a,role=None,disp="approve",nonce=None):
        now=datetime.now(timezone.utc);args={"issued_at":utc(now-timedelta(seconds=1)),"expires_at":utc(now+timedelta(minutes=15)),"nonce":nonce or uuid4().hex}
        if a=="fixture.review":args["disposition"]=disp
        subject=inspect(self.store,self.tid,"fixture-signing-subject",{"action":a,**args})["subject"]
        args["signature"]=self.keys[role or ("approver" if a=="fixture.mutate" else "reviewer")].sign(canonical_bytes(subject)).hex()
        return args
    def start(self):
        self.plan();self.enroll()
    def mutated(self):
        self.start();_,r=self.apply("fixture.mutate",self.signed("fixture.mutate"));self.assertEqual(r.data["fixture_event"],"mutated")
        return r
    def verified(self):
        self.mutated();_,r=self.apply("fixture.verify");self.assertEqual(r.data["fixture_event"],"verified");return r
    def reviewed(self):
        self.verified();self.apply("fixture.review",self.signed("fixture.review"))
    def ready(self):
        self.reviewed();self.apply("fixture.trace");self.apply("fixture.ready")
    def test_full_ac32(self):
        head=self.git("rev-parse","HEAD");idx=(self.root/".git/index").read_bytes()
        self.ready();_,r=self.apply("fixture.complete")
        self.assertTrue(r.data["application_verified"]);self.assertFalse(r.data["human_identity_verified"])
        self.assertEqual(self.source.read_bytes(),CORRECTED);self.assertEqual(head,self.git("rev-parse","HEAD"));self.assertEqual(idx,(self.root/".git/index").read_bytes())
        p=self.store.view();self.assertEqual(p.task(self.tid)["state"],"COMPLETED")
        co=p.ref(r.data["completion_ref"],self.tid,"completion");self.assertEqual(len(co["trace_refs"]),3);self.assertTrue(all(x["status"]=="pass" for x in co["gate_results"]))
        self.assertTrue(self.store.check().consistent)
        self.assertEqual(list((self.root/".aserf/runtime/fixture-effects").glob("*/retained-source"))[0].read_bytes(),ORIGINAL)
    def test_same_key_enrollment_denied(self):
        self.plan();args={"approver_key":self.encoded["approver_key"],"reviewer_key":self.encoded["approver_key"]}
        with self.assertRaises(AserfError):self.apply("fixture.enroll",args)
    def test_wrong_role_signature(self):
        self.start()
        with self.assertRaises(AserfError):self.apply("fixture.mutate",self.signed("fixture.mutate",role="reviewer"))
        self.assertEqual(self.source.read_bytes(),ORIGINAL)
    def test_forged_permit(self):
        self.start();a=self.signed("fixture.mutate");a["signature"]="0"*128
        with self.assertRaises(AserfError):self.apply("fixture.mutate",a)
    def test_plan_only_denied(self):
        self.plan(mode="PLAN_ONLY",risk="R1",native=False)
        with self.assertRaises(AserfError):self.enroll()
    def test_unauthorized_preseeded_edit(self):
        self.source.write_bytes(CORRECTED);self.plan()
        with self.assertRaises(AserfError):self.enroll()
    def test_precheck_source_drift(self):
        self.start();a=self.signed("fixture.mutate");self.source.write_bytes(CORRECTED)
        with self.assertRaises(AserfError):self.apply("fixture.mutate",a)
    def test_extra_path_after_signature(self):
        self.start();a=self.signed("fixture.mutate");(self.root/"extra").touch()
        with self.assertRaises(AserfError):self.apply("fixture.mutate",a)
    def test_interrupt_and_reconcile(self):
        self.start();i,r=self.apply("fixture.mutate",self.signed("fixture.mutate"),effect=False)
        def crash(point):
            if point=="fixture_after_exchange":raise RuntimeError("Intentional interruption")
        self.store._failure_hook=crash
        with self.assertRaises(RuntimeError):execute(self.store,i,r)
        self.store._failure_hook=None
        self.assertEqual(self.source.read_bytes(),CORRECTED)
        _,reconciled=self.apply("fixture.reconcile",{"invocation_ref":r.data["invocation_ref"]})
        self.assertEqual(reconciled.data["outcome"],"unknown")
        with self.assertRaises(AserfError):self.apply("fixture.verify")
        self.assertTrue(self.store.check().consistent)
    def test_pending_never_abandoned_as_legacy_check(self):
        self.start();_,r=self.apply("fixture.mutate",self.signed("fixture.mutate"),effect=False)
        with self.assertRaises(AserfError):self.apply("verification.abandon",{"invocation_ref":r.data["invocation_ref"]})
        self.assertEqual(self.source.read_bytes(),ORIGINAL)
    def test_pending_replay_denied(self):
        self.start();i,r=self.apply("fixture.mutate",self.signed("fixture.mutate"),effect=False)
        replay=self.store.commit(i,Consent(self.store.preview(i).digest,True))
        self.assertTrue(replay.replayed)
        with self.assertRaises(AserfError):execute(self.store,i,replay)
        self.assertEqual(self.source.read_bytes(),ORIGINAL)
    def test_revoked_permit(self):
        self.start();args=self.signed("fixture.mutate");self.apply("fixture.revoke",{"role":"approver"})
        with self.assertRaises(AserfError):self.apply("fixture.mutate",args)
    def test_signed_rejection_blocks_completion(self):
        self.verified();self.apply("fixture.review",self.signed("fixture.review",disp="reject"))
        with self.assertRaises(AserfError):self.apply("fixture.trace")
    def test_review_wrong_role(self):
        self.verified()
        with self.assertRaises(AserfError):self.apply("fixture.review",self.signed("fixture.review",role="approver"))
    def test_post_ready_mode_drift(self):
        self.ready();self.source.chmod(0o755)
        with self.assertRaises(AserfError):self.apply("fixture.complete")
    def test_post_ready_revocation(self):
        self.ready();self.apply("fixture.revoke",{"role":"reviewer"})
        with self.assertRaises(AserfError):self.apply("fixture.complete")
    def test_missing_trace_denied(self):
        self.reviewed()
        with self.assertRaises(AserfError):self.apply("fixture.ready")
    def test_external_native_failure_no_promotion(self):
        self.mutated()
        from aserf.infrastructure.synthetic_runner import normalized
        with patch("aserf.infrastructure.fixture_execution.execute_application",return_value=normalized("blocked",reason="ISOLATION_UNAVAILABLE")):
            _,r=self.apply("fixture.verify")
        self.assertEqual(r.data["outcome"],"unknown")
        with self.assertRaises(AserfError):self.apply("fixture.review",{})
if __name__=="__main__":unittest.main()
