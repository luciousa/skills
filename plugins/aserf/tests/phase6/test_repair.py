"""Synthetic same-head recovery, no rollback and fault handling."""
import tempfile,unittest,subprocess,os
from pathlib import Path
from uuid import uuid4
from aserf.application.project import ProjectInitializer,LocalInitConsent
from aserf.infrastructure.resources import ContractRegistry
from aserf.infrastructure.governance_store import GovernanceStore,Consent
from aserf.infrastructure.backup import backup_preview,make_backup
from aserf.infrastructure import active_restore as repair
from aserf.domain.errors import AserfError
from aserf.infrastructure.state import COMMITS

class ActiveRepair(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        from aserf.domain.synthetic_application import PATH,ORIGINAL
        (self.root/PATH).write_bytes(ORIGINAL)
        env={**os.environ,"GIT_CONFIG_GLOBAL":"/dev/null","GIT_CONFIG_SYSTEM":"/dev/null","GIT_TERMINAL_PROMPT":"0"}
        for args in (["init","-q","--object-format=sha1"],["add",PATH],["-c","user.name=Synthetic","-c","user.email=fixture@localhost","commit","-qm","Original fixture"]):
            subprocess.run(["git","-C",str(self.root),"-c","core.hooksPath=/dev/null",*args],env=env,check=True,capture_output=True)
        reg=ContractRegistry();init=ProjectInitializer(reg);q=init.preview(self.root,"Repair fixture",["generic"],synthetic_application=True)
        self.project=init.initialize(self.root,"Repair fixture",["generic"],LocalInitConsent(q.proposal_digest,True),synthetic_application=True)
        self.store=GovernanceStore(self.project,reg);self.create();self.before=self.store._scan().last_commit
        q=backup_preview(self.store,"backup-healthy");make_backup(self.store,"backup-healthy",q["proposal_digest"],True)
        self.record=next((self.root/COMMITS).glob("*/record-00.json"));self.raw=self.record.read_bytes()
    def create(self):
        key="repair-test-"+uuid4().hex
        i={"action":"task.create","args":{"title":"Synthetic task","intent":"Synthetic metadata repair test","mode":"PLAN_ONLY","risk":"R1"},
            "request_id":key,"correlation_id":key,"task_id":None,"expected_revision":None,"project_id":self.project.project_id,"policy_digest":self.project.policy_digest}
        self.store.commit(i,Consent(self.store.preview(i).digest,True))
    def damage(self):self.record.write_bytes(b'BROKEN')
    def preview(self):return repair.preview(self.store,"backup-healthy","repair-test")
    def apply(self,q):return repair.apply(self.store,"backup-healthy","repair-test",q["proposal_digest"],True)
    def test_corruption_repaired_retained(self):
        self.damage();self.assertFalse(self.store.check().consistent)
        q=self.preview();r=self.apply(q);self.assertTrue(r["active_repaired"]);self.assertTrue(self.store.check().consistent)
        self.assertEqual(self.store._scan().last_commit,self.before);self.assertEqual(self.record.read_bytes(),self.raw)
        self.assertEqual((self.root/r["retained_generation"]/self.record.relative_to(self.root/COMMITS)).read_bytes(),b'BROKEN')
        self.create();self.assertTrue(self.store.check().consistent)
    def test_missing_payload_repaired(self):
        self.record.unlink();self.apply(self.preview());self.assertEqual(self.record.read_bytes(),self.raw)
    def test_no_rollback(self):
        self.create();self.damage()
        with self.assertRaises(AserfError):self.preview()
    def test_manifest_damage_denied(self):
        (self.record.parent/"manifest.json").write_bytes(b'BROKEN')
        with self.assertRaises(AserfError):self.preview()
    def test_confirmation_binding(self):
        self.damage();q=self.preview();self.record.write_bytes(b'NEW DAMAGE')
        with self.assertRaises(AserfError):self.apply(q)
    def test_noop_denied(self):
        with self.assertRaises(AserfError):self.preview()
    def test_interruption_after_exchange(self):
        self.damage();q=self.preview()
        def hook(point):
            if point=="active_restore_after_exchange":raise RuntimeError("Injected")
        self.store._failure_hook=hook
        with self.assertRaises(RuntimeError):self.apply(q)
        self.store._failure_hook=None
        self.assertFalse(self.store.check().consistent)
        with self.assertRaises(AserfError):self.create()
        v=repair.inspect(self.store,"repair-test");self.assertEqual(v["status"],"unknown-pending")
        r=repair.reconcile(self.store,"repair-test",v["proposal_digest"],True)
        self.assertTrue(r["active_repaired"]);self.assertTrue(self.store.check().consistent)
    def test_interruption_before_exchange(self):
        self.damage();q=self.preview()
        def hook(point):
            if point=="active_restore_before_exchange":raise RuntimeError("Injected")
        self.store._failure_hook=hook
        with self.assertRaises(RuntimeError):self.apply(q)
        self.store._failure_hook=None;v=repair.inspect(self.store,"repair-test")
        r=repair.reconcile(self.store,"repair-test",v["proposal_digest"],True)
        self.assertFalse(r["active_repaired"]);self.assertFalse(self.store.check().consistent)
        self.assertEqual(self.record.read_bytes(),b'BROKEN')

    def test_backup_migration(self):
        from aserf.infrastructure import backup_migration as m
        q=m.preview(self.store,"backup-healthy","migration-test")
        r=m.apply(self.store,"backup-healthy","migration-test",q["proposal_digest"],True)
        self.assertTrue(r["transformed"]);self.assertTrue(r["semantic_replay_verified"]);self.assertEqual(r["head_digest"],self.before)
        self.assertEqual(r["canonical_schema_version"],"1.0.0");self.assertFalse(r["live_activation"])
        self.assertEqual(self.store._scan().last_commit,self.before)
        self.assertEqual(m.inspect(self.store,"migration-test"),r)
        blob=next((self.root/m.ROOT/"migration-test"/"blobs").iterdir());blob.write_bytes(b'BROKEN')
        with self.assertRaises(AserfError):m.inspect(self.store,"migration-test")
    def test_migration_partial_inert(self):
        from aserf.infrastructure import backup_migration as m
        q=m.preview(self.store,"backup-healthy","migration-test")
        def hook(point):
            if point=="backup_migration_before_manifest":raise RuntimeError("Injected")
        self.store._failure_hook=hook
        with self.assertRaises(RuntimeError):m.apply(self.store,"backup-healthy","migration-test",q["proposal_digest"],True)
        self.store._failure_hook=None
        with self.assertRaises(AserfError):m.inspect(self.store,"migration-test")
        self.assertTrue(self.store.check().consistent);self.assertEqual(self.store._scan().last_commit,self.before)
