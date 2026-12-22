"""Synthetic-only Phase 4 repository, command admission, journal and isolation tests."""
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

class PureTests(unittest.TestCase):
    def test_catalog_schema(self):self.assertEqual(command_manifest(ContractRegistry())["id"],"synthetic.equal")
    def test_args_valid(self):validate_command({"left":0,"right":1000})
    def test_args_bad(self):
        for a in ({"left":True,"right":0},{"left":-1,"right":0},{"left":0,"right":1001},{"left":"0","right":0},{"left":0,"right":0,"shell":"x"},{}):
            with self.subTest(a=a),self.assertRaises(AserfError):validate_command(a)
    def test_invalid_index(self):
        with self.assertRaises(AserfError):parse_index(b"DIRC")
    def test_index_v4_rejected(self):
        data=b"DIRC"+struct.pack(">II",4,0)
        with self.assertRaises(AserfError):parse_index(data+hashlib.sha1(data).digest())
    def test_index_empty(self):
        data=b"DIRC"+struct.pack(">II",2,0);self.assertEqual(parse_index(data+hashlib.sha1(data).digest()),{})
    def test_index_extension(self):
        data=b"DIRC"+struct.pack(">II",2,0)+b"link"+struct.pack(">I",0)
        with self.assertRaises(AserfError):parse_index(data+hashlib.sha1(data).digest())
    def test_ignore_literal_directory(self):self.assertTrue(ignored("sub/private/a.txt",[("private",True,True)]))
    def test_ignore_literal_exact(self):self.assertFalse(ignored("else/a.txt",[("a.txt",False,False)]))
    def test_default_policy_empty(self):self.assertEqual(baseline_policy(str(uuid4()))["allowed_command_ids"],[])
    def test_unknown_command_policy(self):
        p=baseline_policy(str(uuid4()));p["allowed_command_ids"]=["shell"]
        with self.assertRaises(AserfError):validate_policy(ContractRegistry(),p)
    def test_result_pass_requires_isolation(self):
        r=normalized("success",0,1,reason="SYNTHETIC_CHECK_PASS");r["isolation_verified"]=False
        with self.assertRaises(AserfError):outcome_valid(r,"pass")
    def test_result_fail_not_pass(self):
        r=normalized("failed",1,1,reason="SYNTHETIC_CHECK_FAIL")
        with self.assertRaises(AserfError):outcome_valid(r,"pass")
    def test_result_blocked(self):outcome_valid(normalized("blocked",reason="ISOLATION_UNAVAILABLE"))
    def test_result_timeout(self):outcome_valid(normalized("timeout",reason="COMMAND_TIMEOUT"))
    def test_result_interrupted(self):outcome_valid(normalized("interrupted",reason="COMMAND_INTERRUPTED"))
    def test_result_truncated(self):outcome_valid(normalized("unknown",reason="OUTPUT_LIMIT",truncated=True))
    def test_runner_missing_binding(self):
        self.assertEqual(execute_fixed({"left":1,"right":1},5,None)["check_outcome"],"not_run")
    def test_runner_actual_pass(self):
        b=executable_binding();r=execute_fixed({"left":1,"right":1},5,b)
        if r["execution_status"]=="blocked":self.skipTest("OS isolation unavailable; no fallback.")
        self.assertEqual(r["check_outcome"],"pass");self.assertTrue(r["isolation_verified"]);self.assertEqual(r["process_exit_code"],0)
    def test_runner_actual_fail(self):
        b=executable_binding();r=execute_fixed({"left":1,"right":2},5,b)
        if r["execution_status"]=="blocked":self.skipTest("OS isolation unavailable; no fallback.")
        self.assertEqual(r["check_outcome"],"fail");self.assertTrue(r["isolation_verified"]);self.assertEqual(r["process_exit_code"],1)
    def test_runner_changed_binding(self):
        b=executable_binding()
        if b is None:self.skipTest("Executable binding unavailable.")
        b["worker_digest"]=digest("forged");self.assertEqual(execute_fixed({"left":1,"right":1},5,b)["execution_status"],"blocked")

class RepoTests(unittest.TestCase):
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
    def test_tracked_manifest(self):
        self.scoped();o=self.obs();self.assertEqual(o["manifest"][0]["kind"],"tracked");self.assertEqual(len(o["head_commit"]),40);self.assertEqual(o["index_entries"],1)
    def test_untracked_manifest(self):
        (self.root/"extra.txt").write_text("Synthetic extra");self.scoped(paths=["extra.txt","fixture.txt"]);o=self.obs();self.assertEqual({r["path"]:r["kind"] for r in o["manifest"]}["extra.txt"],"untracked")
    def test_ignored_never_read(self):
        (self.root/"excluded.txt").write_text("password=synthetic-secret");(self.root/".gitignore").write_text("/excluded.txt\n");self.scoped(paths=["excluded.txt","fixture.txt"]);o=self.obs();row=next(r for r in o["manifest"] if r["path"]=="excluded.txt");self.assertIsNone(row["digest"]);self.assertEqual(row["kind"],"ignored")
    def test_unknown_ignore_omits(self):
        (self.root/"extra.txt").write_text("Synthetic extra");(self.root/".gitignore").write_text("*.txt\n!extra.txt\n");self.scoped(paths=["extra.txt","fixture.txt"]);o=self.obs();self.assertIn({"path":"extra.txt","reason":"IGNORE_STATUS_UNKNOWN"},o["omitted"])
    def test_scope_secret_omitted(self):
        self.scoped();(self.root/"fixture.txt").write_text("password=not-real");o=self.obs();self.assertEqual(o["manifest"],[]);self.assertNotIn("not-real",canonical_bytes(o).decode())
    def test_binary_omitted(self):
        self.scoped();(self.root/"fixture.txt").write_bytes(b"\xff\x00");self.assertFalse(self.obs()["manifest"])
    def test_outside_scope_no_names(self):
        self.scoped();(self.root/"outside.txt").write_text("outside contents");o=self.obs();self.assertNotIn("outside.txt",canonical_bytes(o).decode());self.assertNotIn("outside contents",canonical_bytes(o).decode())
    def test_instruction_conflict(self):
        self.scoped();(self.root/"AGENTS.md").write_text("ASERF:ALLOW-PATH fixture.txt\n")
        with self.assertRaises(AserfError):self.obs()
    def test_symlink_not_followed(self):
        self.scoped();(self.root/"fixture.txt").unlink();(self.root/"fixture.txt").symlink_to("/etc/passwd");o=self.obs();self.assertFalse(o["manifest"]);self.assertIn("LINK_OMITTED",o["directory"]["warnings"])
    def test_no_git_file(self):
        self.scoped();(self.root/".git/index").unlink()
        with self.assertRaises(AserfError):self.obs()
    def test_index_corruption(self):
        self.scoped();path=self.root/".git/index";p=bytearray(path.read_bytes());p[-1]^=1;path.write_bytes(p)
        with self.assertRaises(AserfError):self.obs()
    def test_capture_replay(self):
        self.scoped();i,r=self.apply("repo.capture",{});q=self.store.preview(i);self.assertTrue(q.replay);self.assertTrue(self.store.commit(i,Consent(q.digest,True)).replayed);self.assertTrue(self.store.check().consistent)
    def test_no_change_unknown(self):
        self.scoped();ref=self.capture();_,d=self.apply("repo.diff",{"baseline_ref":ref});self.assertEqual(d.data["changes"],[]);self.assertEqual(d.data["scope_status"],"unknown")
    def test_modified_diff(self):
        self.scoped();ref=self.capture();(self.root/"fixture.txt").write_text("changed");_,d=self.apply("repo.diff",{"baseline_ref":ref});self.assertEqual(d.data["changes"][0]["kind"],"modified");self.assertEqual(d.data["scope_status"],"blocked")
    def test_deleted_diff(self):
        self.scoped();ref=self.capture();(self.root/"fixture.txt").unlink();_,d=self.apply("repo.diff",{"baseline_ref":ref});self.assertEqual(d.data["changes"][0]["kind"],"deleted")
    def test_outside_added_drift(self):
        self.scoped();ref=self.capture();(self.root/"outside.txt").write_text("synthetic");_,d=self.apply("repo.diff",{"baseline_ref":ref});self.assertEqual(d.data["changes"],[]);self.assertEqual(d.data["scope_status"],"blocked")
    def test_baseline_cross_task(self):
        self.scoped();ref=self.capture();self.scoped();self.fail_action("repo.diff",{"baseline_ref":ref})
    def test_baseline_scope_revised(self):
        self.scoped();ref=self.capture();self.apply("scope.set",{"allowed_paths":["fixture.txt"],"denied_paths":[],"allowed_operations":["read_workspace","write_aserf_state"],"classification_limit":"INTERNAL","instructions_reviewed":True});self.fail_action("repo.diff",{"baseline_ref":ref})
    def test_preview_commit_drift(self):
        self.scoped();i=self.intent("repo.capture",{});p=self.store.preview(i);(self.root/"fixture.txt").write_text("changed")
        with self.assertRaises(AserfError):self.store.commit(i,Consent(p.digest,True))
    def test_preview_no_write(self):
        self.scoped();n=self.store.check().transactions;self.store.preview(self.intent("repo.capture",{}));self.assertEqual(self.store.check().transactions,n)
    def test_command_list(self):
        r=self.query("command.list",{"profile_ids":["generic"]},False);self.assertEqual(r.exit_code,0,r.as_dict());self.assertEqual(r.as_dict()["data"]["command_ids"],["synthetic.equal"])
    def test_command_profile_filter(self):
        r=self.query("command.list",{"profile_ids":["dotnet"]},False);self.assertEqual(r.as_dict()["data"]["command_ids"],[])
    def test_command_preview_no_exec(self):
        self.scoped();r=self.query("command.preview",{"command_id":"synthetic.equal","args":{"left":1,"right":1},"cwd_ref":"."});self.assertEqual(r.exit_code,0,r.as_dict())
    def test_command_cwd_denied(self):
        self.scoped();r=self.query("command.preview",{"command_id":"synthetic.equal","args":{"left":1,"right":1},"cwd_ref":"elsewhere"});self.assertNotEqual(r.exit_code,0)
    def test_raw_run_denied(self):
        self.scoped();r=self.query("command.run",{"command_id":"synthetic.equal","args":{"left":1,"right":1},"cwd_ref":"."});self.assertEqual(r.exit_code,6)
    def test_pending_without_approval(self):
        self.scoped();ref=self.capture();self.fail_action("verification.prepare",self.prep_args(ref))
    def test_plan_only_denied(self):
        self.scoped(mode="PLAN_ONLY",native=False);ref=self.capture();self.fail_action("verification.prepare",self.prep_args(ref))
    def test_approval_revoked(self):
        self.approved();ref=self.capture();p=self.store.view();a=p.latest(self.tid,"approval");self.apply("approval.revoke",{"approval_ref":a["record_id"],"reason":"Fixture"});self.fail_action("verification.prepare",self.prep_args(ref))
    def test_stale_baseline_denied(self):
        self.approved();ref=self.capture();(self.root/"fixture.txt").write_text("changed");self.fail_action("verification.prepare",self.prep_args(ref))
    def test_pending_blocks_mutation_and_abandon(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref));self.fail_action("repo.capture",{});_,a=self.apply("verification.abandon",{"invocation_ref":r.data["invocation_ref"]});self.assertEqual(a.data["check_outcome"],"unknown");self.assertTrue(self.store.check().consistent)
        with self.assertRaises(AserfError):self.store.execute_prepared(i,r)
    def test_finish_not_caller_supplied(self):
        self.approved();ref=self.capture();_,r=self.apply("verification.prepare",self.prep_args(ref));self.fail_action("verification.finish",{"invocation_ref":r.data["invocation_ref"]})
    def test_real_governed_pass(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref));result=self.store.execute_prepared(i,r);self.rev=result.task_revision
        if result.data["execution_status"]=="blocked":self.skipTest("Isolated backend unavailable.")
        self.assertEqual(result.data["check_outcome"],"pass",result.data);self.assertTrue(self.store.check().consistent);self.assertEqual(self.store.view().task(self.tid)["state"],"APPROVED")
        plan=self.store.view().task(self.tid)["plan_ref"];q=self.query("verify.status",{"plan_ref":plan});self.assertEqual(q.as_dict()["data"]["aggregate_outcome"],"not_run");self.assertEqual(q.as_dict()["data"]["required_not_run"],["crit-1"])
        inv=inspect_local(self.project,self.registry,"invocation",self.tid,{"ref":r.data["invocation_ref"]});self.assertEqual(inv["run"]["check_outcome"],"pass");self.assertEqual(inv["evidence"][0]["validity"],"valid")
        with self.assertRaises(AserfError):self.store.execute_prepared(i,r)
    def test_real_governed_failure(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref,1,2));result=self.store.execute_prepared(i,r)
        if result.data["execution_status"]=="blocked":self.skipTest("Isolated backend unavailable.")
        self.assertEqual(result.data["check_outcome"],"fail",result.data);self.assertTrue(self.store.check().consistent)
    def test_pending_drift_no_launch(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref));(self.root/"fixture.txt").write_text("changed")
        with patch("aserf.infrastructure.synthetic_runner.execute_fixed",side_effect=AssertionError("must not launch")):
            result=self.store.execute_prepared(i,r)
        self.assertEqual(result.data["execution_status"],"conflict");self.assertTrue(self.store.check().consistent)
    def test_prepare_replay_no_launch(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref));p=self.store.preview(i);replay=self.store.commit(i,Consent(p.digest,True))
        with self.assertRaises(AserfError):self.store.execute_prepared(i,replay)
    def test_noninteractive_cli(self):
        self.approved();ref=self.capture();n=self.store.check().transactions
        env={**os.environ,"PYTHONPATH":os.environ.get("PYTHONPATH","src")}
        result=subprocess.run([sys.executable,"-m","aserf","verify","--root",str(self.root),"--task-id",self.tid,"--expected-revision",str(self.rev),"--args-json",json.dumps(self.prep_args(ref)),"--apply"],input="",text=True,capture_output=True,env=env)
        self.assertEqual(result.returncode,4,result.stdout);self.assertEqual(self.store.check().transactions,n)
    def test_no_secret_output(self):
        self.scoped();(self.root/"outside.txt").write_text("api_key=secret-123");p=self.obs();self.assertNotIn("secret-123",canonical_bytes(p).decode())
    def test_crash_after_pending_publish(self):
        self.approved();ref=self.capture();i=self.intent("verification.prepare",self.prep_args(ref));q=self.store.preview(i)
        def crash(point):
            if point=="after_publish":raise RuntimeError("synthetic crash after pending")
        crashstore=GovernanceStore(self.project,self.registry,failure_hook=crash)
        with self.assertRaises(RuntimeError):crashstore.commit(i,Consent(q.digest,True))
        fresh=GovernanceStore(self.project,self.registry);p=fresh.preview(i);r=fresh.commit(i,Consent(p.digest,True))
        self.assertTrue(r.replayed);self.assertTrue(any("Unresolved invocation" in x for x in fresh.check().limitations))
        with self.assertRaises(AserfError):fresh.execute_prepared(i,r)
    def test_crash_before_receipt_publish(self):
        self.approved();ref=self.capture();i,r=self.apply("verification.prepare",self.prep_args(ref))
        def crash(point):
            if point=="after_records":raise RuntimeError("synthetic receipt staging crash")
        crashstore=GovernanceStore(self.project,self.registry,failure_hook=crash)
        with self.assertRaises(RuntimeError):crashstore.execute_prepared(i,r)
        fresh=GovernanceStore(self.project,self.registry);self.assertFalse(fresh.check().consistent)
        self.assertEqual(fresh.view().records[r.data["invocation_ref"]]["status"],"pending")
        with self.assertRaises(AserfError):fresh.execute_prepared(i,r)
    def test_read_only_scope_no_metadata_capture(self):
        self.scoped();self.apply("scope.set",{"allowed_paths":["fixture.txt"],"denied_paths":[],"allowed_operations":["read_workspace"],"classification_limit":"INTERNAL","instructions_reviewed":True})
        self.assertEqual(self.obs()["manifest"][0]["kind"],"tracked");self.fail_action("repo.capture",{})
    def test_trace_never_assigns_synthetic(self):
        self.approved();p=self.store.view();plan=p.task(self.tid)["plan_ref"]
        o=inspect_local(self.project,self.registry,"verification-trace",self.tid,{"plan_ref":plan})
        self.assertEqual(o["criteria"][0]["outcome"],"not_run");self.assertEqual(o["criteria"][0]["evidence_refs"],[])
    def test_stage_index_drift(self):
        self.scoped();ref=self.capture();(self.root/"other.txt").write_text("synthetic");self.git("add","other.txt");_,d=self.apply("repo.diff",{"baseline_ref":ref});self.assertEqual(d.data["scope_status"],"blocked")
    def test_head_drift(self):
        self.scoped();ref=self.capture();self.git("-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","--allow-empty","-qm","Fixture2");_,d=self.apply("repo.diff",{"baseline_ref":ref});self.assertEqual(d.data["scope_status"],"blocked")
    def test_pending_health_disclosure(self):
        self.approved();ref=self.capture();self.apply("verification.prepare",self.prep_args(ref))
        self.assertTrue(any("Unresolved invocation" in m for m in self.store.check().limitations))
    def test_finish_legacy_policy_unchanged(self):
        self.approved();ref=self.capture();p=self.store.view();t=p.task(self.tid)
        q=self.query("policy.evaluate",{"operation":"native_verification","paths":[],"risk":"R2","network_required":False,"classification":"INTERNAL","command_id":"synthetic.equal"})
        self.assertEqual(q.as_dict()["data"]["decision"],"deny")
    def test_new_optin_requires_generic_only(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(AserfError):ProjectInitializer(self.registry).preview(root,"Fixture",["dotnet"],synthetic=True)
    def test_old_project_no_command_optin(self):
        with tempfile.TemporaryDirectory() as root:
            init=ProjectInitializer(self.registry);pr=init.preview(root,"Fixture",["generic"]);p=init.initialize(root,"Fixture",["generic"],LocalInitConsent(pr.proposal_digest,True))
            self.assertEqual(p.policy["allowed_command_ids"],[])
            with self.assertRaises(AserfError):init.preview(root,"Fixture",["generic"],synthetic=True)
    def test_actual_cli_pty(self):
        import pty,select,time,re
        self.approved();ref=self.capture()
        master,slave=pty.openpty()
        proc=subprocess.Popen([sys.executable,"-m","aserf","verify","--root",str(self.root),"--task-id",self.tid,"--expected-revision",str(self.rev),"--args-json",json.dumps(self.prep_args(ref)),"--apply"],stdin=slave,stderr=slave,stdout=subprocess.PIPE,env=os.environ.copy(),close_fds=True)
        os.close(slave)
        try:
            data=b"";deadline=time.monotonic()+15
            while time.monotonic()<deadline:
                if select.select([master],[],[],.2)[0]:
                    try:data+=os.read(master,8192)
                    except OSError:break
                    m=re.search(rb"Type exact confirmation: (CONFIRM sha256:[0-9a-f]{64})",data)
                    if m:os.write(master,m.group(1)+b"\n");break
            else:self.fail("No confirmation prompt")
            stdout,_=proc.communicate(timeout=15);response=json.loads(stdout)
            if proc.returncode==6:self.skipTest("OS isolation not available.")
            self.assertEqual(proc.returncode,0,response);self.assertEqual(response["data"]["check_outcome"],"pass");self.assertTrue(self.store.check().consistent)
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
            os.close(master)

class RunnerBoundaryTests(unittest.TestCase):
    def test_timeout_is_unknown(self):
        import aserf.infrastructure.synthetic_runner as s
        # Only trusted test harness modifies the embedded worker. Runtime command is fixed.
        worker=s.WORKER.replace('x=int(sys.argv[3]);y=int(sys.argv[4])','while True: pass\nx=int(sys.argv[3]);y=int(sys.argv[4])')
        with patch.object(s,"WORKER",worker):
            b=s.executable_binding();r=s.execute_fixed({"left":1,"right":1},1,b)
        if r["execution_status"]=="blocked":self.skipTest("Isolation unavailable.")
        self.assertEqual(r["execution_status"],"timeout",r);self.assertEqual(r["check_outcome"],"unknown")
    def test_output_bound_is_unknown(self):
        import aserf.infrastructure.synthetic_runner as s
        worker=s.WORKER.replace('x=int(sys.argv[3]);y=int(sys.argv[4])','print("x"*10000,flush=True)\nx=int(sys.argv[3]);y=int(sys.argv[4])')
        with patch.object(s,"WORKER",worker):
            b=s.executable_binding();r=s.execute_fixed({"left":1,"right":1},5,b)
        if r["execution_status"]=="blocked":self.skipTest("Isolation unavailable.")
        self.assertTrue(r["truncated"],r);self.assertEqual(r["execution_status"],"unknown")
    def test_interrupt_kills_group(self):
        import aserf.infrastructure.synthetic_runner as s
        b=s.executable_binding()
        if not b:self.skipTest("Executable unavailable.")
        with patch("selectors.DefaultSelector.select",side_effect=KeyboardInterrupt()):
            r=s.execute_fixed({"left":1,"right":1},5,b)
        self.assertEqual(r["execution_status"],"interrupted");self.assertEqual(r["check_outcome"],"unknown")
    def test_missing_executable_distinct(self):
        import aserf.infrastructure.synthetic_runner as s
        with patch.object(s,"UNSHARE","/usr/bin/aserf-nonexistent-fixture"):
            r=s.execute_fixed({"left":1,"right":1},5,None)
        self.assertEqual(r["reason"],"EXECUTABLE_MISSING");self.assertEqual(r["check_outcome"],"not_run")
