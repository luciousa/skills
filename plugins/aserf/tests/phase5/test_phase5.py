"""Synthetic-only Phase 5 continuity, quarantine and backup tests."""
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
class ContinuityTests(unittest.TestCase):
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
    def test_checkpoint_resume(self):
        self.scoped();c=self.cp();r=self.cv(c["checkpoint_ref"]);self.assertTrue(r["resume_eligible"],r)
        self.assertTrue(self.resume(c["checkpoint_ref"])["fresh_context_required"]);self.assertEqual(self.store.view().task(self.tid)["state"],"DISCOVERY");self.assertTrue(self.store.check().consistent)
    def test_checkpoint_no_scope(self):
        self.apply("task.create",{"title":"Synthetic","intent":"Synthetic","mode":"IMPLEMENT","risk":"R1"},task_id=None,expected_revision=None);self.transition("DISCOVERY")
        c=self.cp();self.assertIn("SCOPE_MISSING",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_checkpoint_read_only_query(self):
        self.scoped();c=self.cp();n=self.store.check().transactions
        r=self.query("checkpoint.validate",{"checkpoint_ref":c["checkpoint_ref"]}).as_dict();self.assertTrue(r["data"]["resume_eligible"],r);self.assertEqual(n,self.store.check().transactions)
    def test_checkpoint_idempotency(self):
        self.scoped();i,r=self.apply("checkpoint.create",{"suspend":True,"reason_code":"interruption"});p=self.store.preview(i)
        self.assertTrue(self.store.commit(i,Consent(p.digest,True)).replayed)
    def test_nonpaused_checkpoint(self):
        self.scoped();c=self.cp(False);self.assertIn("TASK_NOT_PAUSED",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_wrong_target(self):
        self.scoped();c=self.cp();self.fail_action("task.resume",{"checkpoint_ref":c["checkpoint_ref"],"target_state":"PLANNING"})
    def test_execute_target_denied(self):
        self.scoped();c=self.cp();self.fail_action("task.resume",{"checkpoint_ref":c["checkpoint_ref"],"target_state":"IMPLEMENTING"})
    def test_superseded_checkpoint(self):
        self.scoped();c=self.cp();self.cp();self.assertIn("CHECKPOINT_SUPERSEDED",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_cross_task_checkpoint(self):
        self.scoped();c=self.cp();self.scoped()
        with self.assertRaises(AserfError):self.cv(c["checkpoint_ref"])
    def test_plan_resume(self):
        self.scoped();self.transition("PLANNING");c=self.cp();self.assertTrue(self.cv(c["checkpoint_ref"])["resume_eligible"]);self.resume(c["checkpoint_ref"],"PLANNING")
    def test_approved_resume(self):
        self.approved();c=self.cp();self.assertTrue(self.cv(c["checkpoint_ref"])["resume_eligible"],self.cv(c["checkpoint_ref"]));self.resume(c["checkpoint_ref"],"APPROVED")
    def test_modified_source(self):
        self.scoped();c=self.cp();(self.root/"fixture.txt").write_text("changed")
        self.assertIn("REPOSITORY_CHANGED",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_deleted_source(self):
        self.scoped();c=self.cp();(self.root/"fixture.txt").unlink()
        self.assertFalse(self.cv(c["checkpoint_ref"])["resume_eligible"])
    def test_changed_head(self):
        self.scoped();c=self.cp();self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","--allow-empty","-qm","Second")
        self.assertIn("REPOSITORY_CHANGED",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_changed_index(self):
        self.scoped();c=self.cp();(self.root/"fixture.txt").write_text("changed");self.git("add","fixture.txt")
        self.assertFalse(self.cv(c["checkpoint_ref"])["resume_eligible"])
    def test_instructions_changed(self):
        self.scoped();c=self.cp();(self.root/"AGENTS.md").write_text("ASERF:ALLOW-PATH fixture.txt\n")
        self.assertFalse(self.cv(c["checkpoint_ref"])["resume_eligible"])
    def test_unknown_repo(self):
        self.scoped();(self.root/".git/index").unlink();c=self.cp();self.assertIn("REPOSITORY_UNKNOWN",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_scope_secret_omission(self):
        self.scoped();(self.root/"fixture.txt").write_text("password=FAKE_TEST_SECRET_123");c=self.cp()
        self.assertNotIn("FAKE_TEST_SECRET_123",str(c));self.assertIn("REPOSITORY_OMISSIONS",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_handoff_successor(self):
        self.scoped();c=self.cp();h=self.handoff(c["checkpoint_ref"]);v=continuity_inspect(self.project,self.registry,"handoff",self.tid,{"ref":h["handoff_ref"]})
        self.assertFalse(v["authority"]);self.assertTrue(self.cv(h["checkpoint_ref"])["resume_eligible"]);self.resume(h["checkpoint_ref"])
    def test_handoff_budget(self):
        self.scoped();c=self.cp();self.fail_action("handoff.create",{"checkpoint_ref":c["checkpoint_ref"],"classification":"INTERNAL","max_bytes":1024})
    def test_handoff_class(self):
        self.scoped();c=self.cp();self.fail_action("handoff.create",{"checkpoint_ref":c["checkpoint_ref"],"classification":"RESTRICTED","max_bytes":65536})
    def test_handoff_changes_do_not_rebaseline(self):
        self.scoped();c=self.cp();(self.root/"fixture.txt").write_text("changed");h=self.handoff(c["checkpoint_ref"])
        self.assertIn("HANDOFF_BASELINE_CHANGED",self.cv(h["checkpoint_ref"])["reason_codes"])
    def test_handoff_stale(self):
        self.scoped();c=self.cp();self.cp();self.fail_action("handoff.create",{"checkpoint_ref":c["checkpoint_ref"],"classification":"INTERNAL","max_bytes":65536})
    def test_expiry(self):
        self.scoped();c=self.cp();now=self.store.clock.now()
        from datetime import timedelta
        from aserf.domain.governance import instant,utc
        with patch.object(self.store.clock,"now",return_value=utc(instant(now)+timedelta(days=100))):
            self.assertIn("CHECKPOINT_EXPIRED",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_approval_expiry(self):
        self.approved();c=self.cp();now=self.store.clock.now()
        from datetime import timedelta
        from aserf.domain.governance import instant,utc
        with patch.object(self.store.clock,"now",return_value=utc(instant(now)+timedelta(hours=2))):
            self.assertFalse(self.cv(c["checkpoint_ref"])["resume_eligible"])
    def test_pending_invocation(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref));c=self.cp()
        self.assertIn("INVOCATION_PENDING",self.cv(c["checkpoint_ref"])["reason_codes"])
        with self.assertRaises(AserfError):self.store.execute_prepared(i,r)
    def test_stage_quarantine(self):
        self.scoped();token=self.stage();self.assertFalse(self.store.check().consistent)
        p,r=self.quarantine("stage",token);self.assertEqual(r["status"],"quarantined")
        self.assertEqual((self.root/RECOVERY/p["ref"]/"quarantine/record-00.json").read_bytes(),b"incomplete synthetic bytes")
        self.assertFalse((self.root/STAGING/token).exists());self.assertTrue(self.store.check().consistent)
    def test_stage_empty(self):
        self.scoped();tok="aa"*16;self.store.guard.mkdir_new(STAGING+"/"+tok);self.quarantine("stage",tok);self.assertTrue(self.store.check().consistent)
    def test_unexpected_file(self):
        self.scoped();tok=self.stage();(self.root/STAGING/tok/"unrelated.txt").write_text("synthetic")
        with self.assertRaises(AserfError):proposal(self.store,"stage",tok)
    def test_stage_symlink(self):
        self.scoped();tok=self.stage();(self.root/STAGING/tok/"event.json").symlink_to(self.root/"fixture.txt")
        with self.assertRaises(AserfError):proposal(self.store,"stage",tok)
    def test_stage_drift(self):
        self.scoped();tok=self.stage();p=proposal(self.store,"stage",tok);(self.root/STAGING/tok/"record-00.json").write_bytes(b"changed")
        with self.assertRaises(AserfError):apply_recovery(self.store,"stage",tok,p["proposal_digest"],True)
        self.assertTrue((self.root/STAGING/tok).exists())
    def test_recovery_confirmation(self):
        self.scoped();tok=self.stage();p=proposal(self.store,"stage",tok)
        with self.assertRaises(AserfError):apply_recovery(self.store,"stage",tok,p["proposal_digest"],False)
    def test_legacy_lock(self):
        self.scoped();self.store.guard.write_new(LOCK,canonical_bytes({"schema":"aserf.foundation-lock/v1","project_id":self.project.project_id}));self.assertNotEqual(lock_status(self.store)["status"],"dead-local-owner")
        with self.assertRaises(AserfError):proposal(self.store,"lock","write.lock")
    def test_active_lock(self):
        self.scoped()
        with self.store._lock():
            with self.assertRaises(AserfError):proposal(self.store,"lock","write.lock")
    def test_actual_dead_writer(self):
        if host_identity() is None:self.skipTest("Linux host identity unavailable")
        self.scoped();code='from aserf.application.project import Project;from aserf.infrastructure.resources import ContractRegistry;from aserf.infrastructure.governance_store import GovernanceStore;import sys,os;r=ContractRegistry();s=GovernanceStore(Project.open(sys.argv[1],r),r);c=s._lock();c.__enter__();os._exit(0)'
        subprocess.run([sys.executable,"-c",code,str(self.root)],check=True)
        self.assertEqual(lock_status(self.store)["status"],"dead-local-owner");self.quarantine("lock","write.lock");self.assertTrue(self.store.check().consistent)
    def test_guard_blocks_write(self):
        self.scoped()
        with recovery_guard(self.store):
            with self.assertRaises(AserfError):self.cp()
    def interrupt_recovery(self,point):
        self.scoped();tok=self.stage();p=proposal(self.store,"stage",tok)
        def fail(k):
            if k==point:raise RuntimeError("synthetic interruption")
        with patch.object(self.store,"_hit",side_effect=fail):
            with self.assertRaises(RuntimeError):apply_recovery(self.store,"stage",tok,p["proposal_digest"],True)
        self.assertFalse(self.store.check().consistent);return p
    def test_reconcile_after_intent(self):
        p=self.interrupt_recovery("recovery_after_intent");self.quarantine("reconcile",p["ref"]);self.assertTrue(self.store.check().consistent)
    def test_reconcile_after_move(self):
        p=self.interrupt_recovery("recovery_after_move");self.quarantine("reconcile",p["ref"]);self.assertTrue(self.store.check().consistent)
    def test_reconcile_tamper(self):
        p=self.interrupt_recovery("recovery_after_move");(self.root/RECOVERY/p["ref"]/"quarantine/record-00.json").write_text("tampered")
        with self.assertRaises(AserfError):proposal(self.store,"reconcile",p["ref"])
    def test_completed_quarantine_tamper(self):
        self.scoped();p,_=self.quarantine("stage",self.stage());(self.root/RECOVERY/p["ref"]/"quarantine/record-00.json").write_text("tampered");self.assertFalse(self.store.check().consistent)
    def test_backup_preview_same(self):
        self.scoped();self.cp();b=self.backup();self.assertTrue(b["verified"]);r=restore_preview(self.store,"backup-one");self.assertTrue(r["semantic_replay_verified"]);self.assertEqual(r["active_status"],"same-head");self.assertFalse(r["apply_available"])
    def test_backup_different_head(self):
        self.scoped();self.backup();self.cp();self.assertEqual(restore_preview(self.store,"backup-one")["active_status"],"different-head")
    def test_backup_no_application(self):
        self.scoped();self.backup();m,_=read_backup(self.store,"backup-one");self.assertTrue(all(x["path"].startswith(".aserf/") for x in m["files"]));self.assertFalse((self.root/ROOT/"backup-one/files/fixture.txt").exists())
    def test_backup_overwrite(self):
        self.scoped();self.backup()
        with self.assertRaises(AserfError):backup_preview(self.store,"backup-one")
    def test_backup_denied_stage(self):
        self.scoped();self.stage()
        with self.assertRaises(AserfError):backup_preview(self.store,"backup-one")
    def test_backup_denied_pending(self):
        self.approved();self.apply("verification.prepare",self.prep_args(self.capture()))
        with self.assertRaises(AserfError):backup_preview(self.store,"backup-one")
    def test_backup_preview_drift(self):
        self.scoped();p=backup_preview(self.store,"backup-one");self.cp()
        with self.assertRaises(AserfError):make_backup(self.store,"backup-one",p["proposal_digest"],True)
    def test_backup_confirm(self):
        self.scoped();p=backup_preview(self.store,"backup-one")
        with self.assertRaises(AserfError):make_backup(self.store,"backup-one",p["proposal_digest"],False)
    def test_backup_extra(self):
        self.scoped();self.backup();(self.root/ROOT/"backup-one/files/unexpected").write_text("synthetic")
        with self.assertRaises(AserfError):restore_preview(self.store,"backup-one")
    def test_backup_manifest_tamper(self):
        self.scoped();self.backup();(self.root/ROOT/"backup-one/manifest.json").write_text("{}")
        with self.assertRaises(AserfError):restore_preview(self.store,"backup-one")
    def test_backup_file_tamper(self):
        self.scoped();self.backup();m,_=read_backup(self.store,"backup-one");(self.root/ROOT/"backup-one/files"/m["files"][-1]["path"]).write_text("tampered")
        with self.assertRaises(AserfError):restore_preview(self.store,"backup-one")
    def test_backup_traversal(self):
        self.scoped()
        with self.assertRaises(AserfError):backup_preview(self.store,"../unsafe")
    def test_backup_partial(self):
        self.scoped();p=backup_preview(self.store,"backup-one")
        def fail(k):
            if k=="backup_before_manifest":raise RuntimeError("synthetic interruption")
        with patch.object(self.store,"_hit",side_effect=fail):
            with self.assertRaises(RuntimeError):make_backup(self.store,"backup-one",p["proposal_digest"],True)
        self.assertTrue((self.root/ROOT/"backup-one/files").is_dir())
        with self.assertRaises(AserfError):restore_preview(self.store,"backup-one")
    def test_backup_sensitive(self):
        self.apply("task.create",{"title":"Synthetic","intent":"password=FAKE_TEST_SECRET_123","mode":"IMPLEMENT","risk":"R1"},task_id=None,expected_revision=None)
        with self.assertRaises(AserfError):backup_preview(self.store,"backup-one")
    def test_backup_foreign_project(self):
        self.scoped();self.backup()
        with tempfile.TemporaryDirectory() as d:
            i=ProjectInitializer(self.registry);q=i.preview(Path(d),"Other",["generic"],synthetic=True);project=i.initialize(Path(d),"Other",["generic"],LocalInitConsent(q.proposal_digest,True),synthetic=True)
            shutil.copytree(self.root/ROOT,Path(d)/ROOT)
            with self.assertRaises(AserfError):restore_preview(GovernanceStore(project,self.registry),"backup-one")
    def test_expired_memory_and_packet(self):
        self.scoped();self.transition("PLANNING")
        r=self.apply("requirement.upsert",{"kind":"functional","statement":"Synthetic requirement","priority":"P0","acceptance_criteria":[{"criterion_id":"crit-1","statement":"Synthetic check","required":True,"evidence_kind":"test"}]})[1].data["requirement_ref"]
        m=self.apply("memory.put",{"kind":"fact","topic":"synthetic-fact","source_ref":r,"classification":"INTERNAL","retention_days":1})[1].data["memory_ref"]
        self.apply("context.capture",{"skill_refs":["requirements-analysis"],"source_refs":[m],"max_bytes":12000,"classification":"INTERNAL"})
        c=self.cp();self.assertTrue(self.cv(c["checkpoint_ref"])["resume_eligible"]);now=self.store.clock.now()
        from datetime import timedelta
        from aserf.domain.governance import instant,utc
        with patch.object(self.store.clock,"now",return_value=utc(instant(now)+timedelta(days=8))):
            self.assertIn("CONTEXT_OR_AUTHORITY_CHANGED",self.cv(c["checkpoint_ref"])["reason_codes"])
    def test_noninteractive_recovery_and_backup(self):
        self.scoped();tok=self.stage()
        p=subprocess.run([sys.executable,"-m","aserf","recover","--root",str(self.root),"--kind","stage","--ref",tok,"--apply"],input="",text=True,capture_output=True)
        self.assertEqual(p.returncode,4,p.stdout);self.assertTrue((self.root/STAGING/tok).exists())
        self.quarantine("stage",tok)
        p=subprocess.run([sys.executable,"-m","aserf","state","backup","--root",str(self.root),"--ref","backup-one","--apply"],input="",text=True,capture_output=True)
        self.assertEqual(p.returncode,4,p.stdout);self.assertFalse((self.root/ROOT/"backup-one").exists())
    def test_actual_recovery_cli_pty(self):
        import pty,select,time,re
        self.scoped();tok=self.stage()
        master,slave=pty.openpty()
        proc=subprocess.Popen([sys.executable,"-m","aserf","recover","--root",str(self.root),"--kind","stage","--ref",tok,"--apply"],stdin=slave,stderr=slave,stdout=subprocess.PIPE,close_fds=True)
        os.close(slave)
        try:
            data=b"";deadline=time.monotonic()+15
            while time.monotonic()<deadline:
                if select.select([master],[],[],.1)[0]:
                    data+=os.read(master,65536)
                    match=re.search(rb"Type exact confirmation: (CONFIRM sha256:[a-f0-9]{64})",data)
                    if match:os.write(master,match.group(1)+b"\n");break
            out=proc.communicate(timeout=15)[0]
            self.assertEqual(proc.returncode,0,(out,data));self.assertEqual(json.loads(out)["status"],"quarantined")
            self.assertTrue(self.store.check().consistent)
        finally:
            if proc.poll() is None:proc.kill();proc.communicate()
            os.close(master)
