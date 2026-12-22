import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from aserf.application.service import Service,envelope
from aserf.application.project import ProjectInitializer,LocalInitConsent
from aserf.infrastructure.resources import ContractRegistry
from aserf.domain.jsoncodec import canonical_bytes
from helpers import initialize

class CLITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
    def cli(self,*args,input=None):
        p=subprocess.run([sys.executable,"-m","aserf",*args,"--json"],input=input,capture_output=True,timeout=20)
        self.assertEqual(len(p.stdout.splitlines()),1,p.stderr.decode(errors="replace"))
        result=json.loads(p.stdout)
        self.registry.validate_result(result)
        return p,result
    def test_doctor_no_process_or_network(self):
        service=Service(self.registry)
        with patch("socket.socket.connect",side_effect=AssertionError("Network attempted")),patch("subprocess.Popen",side_effect=AssertionError("Process attempted")):
            result=service.dispatch(envelope("doctor",{}))
        self.assertEqual(result.exit_code,0)
        self.assertIn("native-verification",result.as_dict()["data"]["missing"])
    def test_doctor_cli(self):
        p,d=self.cli("doctor");self.assertEqual(p.returncode,0);self.assertEqual(d["status"],"success")
    def test_preview_no_writes(self):
        p,d=self.cli("project","init","--root",str(self.root),"--name","Fixture","--dry-run")
        self.assertEqual(p.returncode,0);self.assertFalse((self.root/".aserf").exists())
    def test_noninteractive_apply_denied(self):
        p,d=self.cli("project","init","--root",str(self.root),"--name","Fixture","--apply",input=b"yes\n")
        self.assertEqual(p.returncode,4);self.assertFalse((self.root/".aserf").exists())
    def test_raw_request_apply_rejected(self):
        r=envelope("project.init",{"root":str(self.root),"name":"Fixture","profile_ids":["generic"],"policy_ref":".aserf/policy.json"},dry_run=False)
        r["actor"]={"kind":"human-local","ref":"claimed"}
        p,d=self.cli("request","--root",str(self.root),input=canonical_bytes(r))
        self.assertEqual(p.returncode,4);self.assertFalse((self.root/".aserf").exists())
    def test_unknown_cli_flag_no_echo(self):
        p,d=self.cli("doctor","--DO_NOT_ECHO_SYNTHETIC_SECRET")
        self.assertEqual(p.returncode,2);self.assertNotIn("DO_NOT_ECHO",p.stdout.decode()+p.stderr.decode())
    def test_raw_invalid_json(self):
        p,d=self.cli("request",input=b'{"a":1,"a":2}')
        self.assertEqual(p.returncode,2)
    def test_unknown_runtime_operation(self):
        project=initialize(self.root,self.registry)
        r=envelope("task.create",{"title":"Synthetic","intent":"Synthetic only","mode":"PLAN_ONLY","risk":"R1"},project_id=project.project_id)
        p,d=self.cli("request","--root",str(self.root),input=canonical_bytes(r))
        self.assertEqual(p.returncode,6)
    def test_inspect_config_and_state(self):
        project=initialize(self.root,self.registry)
        for args in [("project","inspect"),("config","validate"),("state","check")]:
            with self.subTest(args=args):
                p,d=self.cli(*args,"--root",str(self.root));self.assertEqual(p.returncode,0)
    def test_state_missing_marker(self):
        initialize(self.root,self.registry);(self.root/".aserf/initialized.json").unlink()
        p,d=self.cli("state","check","--root",str(self.root));self.assertEqual(p.returncode,8)
    def test_config_reference_denied(self):
        initialize(self.root,self.registry)
        p,d=self.cli("config","validate","--root",str(self.root),"--config-ref","../secret")
        self.assertNotEqual(p.returncode,0)
    def test_project_id_mismatch(self):
        initialize(self.root,self.registry)
        r=envelope("state.check",{},project_id="11111111-1111-4111-8111-111111111111")
        p,d=self.cli("request","--root",str(self.root),input=canonical_bytes(r))
        self.assertEqual(p.returncode,3)
    def test_request_root_mismatch(self):
        initialize(self.root,self.registry)
        with tempfile.TemporaryDirectory() as other:
            r=envelope("project.inspect",{"root":other})
            p,d=self.cli("request","--root",str(self.root),input=canonical_bytes(r))
            self.assertEqual(p.returncode,3)
    def test_service_init_receipt_local_only(self):
        i=ProjectInitializer(self.registry);p=i.preview(self.root,"Fixture",["generic"])
        r=envelope("project.init",{"root":str(self.root),"name":"Fixture","profile_ids":["generic"],"policy_ref":".aserf/policy.json"},dry_run=False)
        d=Service(self.registry).dispatch(r,root=self.root,local_init_consent=LocalInitConsent(p.proposal_digest,True))
        self.assertEqual(d.exit_code,0);self.assertEqual(d.as_dict()["audit_event_ref"],"init-"+p.project_id)

    def test_doctor_explicit_root_read_only(self):
        p,d=self.cli("doctor","--root",str(self.root))
        self.assertEqual(p.returncode,0);self.assertIn("project-registration",d["data"]["missing"])
        self.assertFalse((self.root/".aserf").exists())
        initialize(self.root,self.registry)
        p,d=self.cli("doctor","--root",str(self.root))
        self.assertEqual(p.returncode,0);self.assertNotIn("project-registration",d["data"]["missing"])

    @unittest.skipUnless(sys.platform.startswith("linux"),"PTY confirmation test requires Linux")
    def test_interactive_initialization_exact_confirmation_fixture(self):
        # Synthetic terminal interaction, not proof of human presence or enterprise authority.
        import os,pty,select,time
        preview=ProjectInitializer(self.registry).preview(self.root,"Fixture",["generic"])
        master,slave=pty.openpty()
        proc=None
        try:
            proc=subprocess.Popen([sys.executable,"-m","aserf","project","init","--root",str(self.root),
                                   "--name","Fixture","--apply","--json"],stdin=slave,stderr=slave,stdout=subprocess.PIPE)
            os.close(slave);slave=-1
            prompt=b"";deadline=time.monotonic()+10
            while b"INITIALIZE " not in prompt and time.monotonic()<deadline:
                ready,_,_=select.select([master],[],[],0.2)
                if ready:
                    try:prompt+=os.read(master,4096)
                    except OSError:break
            self.assertIn(b"INITIALIZE ",prompt)
            os.write(master,("INITIALIZE "+preview.proposal_digest+"\n").encode())
            out,_=proc.communicate(timeout=10)
            self.assertEqual(proc.returncode,0)
            self.assertEqual(len(out.splitlines()),1)
            result=json.loads(out);self.registry.validate_result(result)
            self.assertEqual(result["audit_event_ref"],"init-"+preview.project_id)
            self.assertTrue((self.root/".aserf/initialized.json").is_file())
        finally:
            if proc is not None and proc.poll() is None:proc.kill();proc.wait()
            if slave>=0:os.close(slave)
            os.close(master)
