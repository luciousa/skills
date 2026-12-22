import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from aserf.application.project import Project, ProjectInitializer, LocalInitConsent, CONFIG, POLICY
from aserf.domain.errors import Invalid, Denied, Conflict, Integrity, ApprovalRequired
from aserf.domain.jsoncodec import canonical_bytes, loads
from aserf.infrastructure.filesystem import PathGuard, relative_parts
from aserf.infrastructure.resources import ContractRegistry
from helpers import FrozenClock, initialize

class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.init=ProjectInitializer(self.registry,FrozenClock())
    def test_preview_idempotent_read_only(self):
        p=self.init.preview(self.root,"Fixture",["generic"])
        q=self.init.preview(self.root,"Fixture",["generic"])
        self.assertEqual(p,q);self.assertFalse((self.root/".aserf").exists())
    def test_unique_identity(self):
        a=self.root/"a";b=self.root/"b";a.mkdir();b.mkdir()
        self.assertNotEqual(self.init.preview(a,"Same",["generic"]).project_id,self.init.preview(b,"Same",["generic"]).project_id)
    def test_approved_initialization_and_marker(self):
        p=initialize(self.root,self.registry)
        self.assertEqual(Project.open(self.root,self.registry).project_id,p.project_id)
        marker=loads((self.root/".aserf/initialized.json").read_bytes())
        self.assertEqual(marker["authority_scope"],"local-session-consent-only")
        self.assertEqual(marker["record_id"],"init-"+p.project_id)
    def test_stale_consent(self):
        p=self.init.preview(self.root,"A",["generic"])
        with self.assertRaises(ApprovalRequired):self.init.initialize(self.root,"B",["generic"],LocalInitConsent(p.proposal_digest,True))
        self.assertFalse((self.root/".aserf").exists())
    def test_no_consent(self):
        p=self.init.preview(self.root,"A",["generic"])
        with self.assertRaises(ApprovalRequired):self.init.initialize(self.root,"A",["generic"],LocalInitConsent(p.proposal_digest,False))
        self.assertFalse((self.root/".aserf").exists())
    def test_existing_idempotent(self):
        p=initialize(self.root,self.registry);old=(self.root/CONFIG).read_bytes()
        q=self.init.preview(self.root,"Synthetic Project",["generic"])
        self.assertTrue(q.existing)
        self.assertEqual(q.config_digest,p.config_digest)
        self.init.initialize(self.root,"Synthetic Project",["generic"],LocalInitConsent(q.proposal_digest,True))
        self.assertEqual((self.root/CONFIG).read_bytes(),old)
    def test_existing_different_init_conflict(self):
        initialize(self.root,self.registry)
        old=(self.root/CONFIG).read_bytes()
        with self.assertRaises(Conflict):self.init.preview(self.root,"Other",["generic"])
        self.assertEqual((self.root/CONFIG).read_bytes(),old)
    def test_existing_incomplete_directory_preserved(self):
        (self.root/".aserf").mkdir();(self.root/".aserf/custom.txt").write_text("preserve")
        with self.assertRaises(Conflict):self.init.preview(self.root,"A",["generic"])
        self.assertEqual((self.root/".aserf/custom.txt").read_text(),"preserve")
    def test_project_state_copy_rejected(self):
        a=self.root/"a";b=self.root/"b";a.mkdir();b.mkdir()
        initialize(a,self.registry);shutil.copytree(a/".aserf",b/".aserf")
        with self.assertRaises(Denied):Project.open(b,self.registry)
    def test_edited_config_marker_mismatch(self):
        initialize(self.root,self.registry);data=loads((self.root/CONFIG).read_bytes());data["name"]="different"
        (self.root/CONFIG).write_bytes(canonical_bytes(data))
        with self.assertRaises(Integrity):Project.open(self.root,self.registry)
    def test_policy_digest_tamper(self):
        initialize(self.root,self.registry);data=loads((self.root/POLICY).read_bytes());data["revision"]=2
        (self.root/POLICY).write_bytes(canonical_bytes(data))
        with self.assertRaises(Integrity):Project.open(self.root,self.registry)
    def test_unknown_profile(self):
        with self.assertRaises(Invalid):self.init.preview(self.root,"A",["unknown"])
    def test_custom_policy_path_denied(self):
        with self.assertRaises(Denied):self.init.preview(self.root,"A",["generic"],"outside-policy.json")
    def test_case_alias(self):
        (self.root/"Folder").mkdir()
        with self.assertRaises(Denied):PathGuard(self.root).target("folder",must_exist=False)
    def test_lexical_adversarial_paths(self):
        for path in ("../secret","a/../b","/etc/passwd","C:/a","C:relative","\\\\server\\share","a\\b","a:ads","a//b","a/./b","NUL.txt","COM1","a/space ","a/dot.","a\x00b"):
            with self.subTest(path=path),self.assertRaises((Denied,Invalid)):relative_parts(path)
    def test_root_parent_traversal(self):
        (self.root/"child").mkdir()
        with self.assertRaises(Denied):PathGuard(str(self.root/"child"/".."))
    def test_existing_file_no_clobber(self):
        x=self.root/"x";x.write_text("old")
        with self.assertRaises(Conflict):PathGuard(self.root).write_new("x",b"new")
        self.assertEqual(x.read_text(),"old")
    @unittest.skipUnless(hasattr(os,"symlink"),"Symlink unavailable")
    def test_symlink_escape(self):
        a=self.root/"a";b=self.root/"b";a.mkdir();b.mkdir();(b/"private.txt").write_text("synthetic")
        try:(a/"link").symlink_to(b,target_is_directory=True)
        except OSError:self.skipTest("Symlink unavailable to current account")
        with self.assertRaises(Denied):PathGuard(a).read("link/private.txt",max_bytes=100)
    @unittest.skipUnless(hasattr(os,"symlink"),"Symlink unavailable")
    def test_symlink_root(self):
        a=self.root/"real";a.mkdir()
        try:(self.root/"alias").symlink_to(a,target_is_directory=True)
        except OSError:self.skipTest("Symlink unavailable to current account")
        with self.assertRaises(Denied):PathGuard(self.root/"alias")
    def test_hard_link_denied(self):
        (self.root/"original").write_text("synthetic")
        try:os.link(self.root/"original",self.root/"alias")
        except OSError:self.skipTest("Hard link unavailable")
        with self.assertRaises(Denied):PathGuard(self.root).read("alias",max_bytes=100)
    def test_read_bound(self):
        (self.root/"large").write_bytes(b"x"*100)
        with self.assertRaises(Invalid):PathGuard(self.root).read("large",max_bytes=10)

    def test_ignore_bootstrap_preserves_existing_root_files(self):
        (self.root/".gitignore").write_text("existing\n")
        (self.root/"README.md").write_text("existing project")
        initialize(self.root,self.registry)
        self.assertEqual((self.root/".gitignore").read_text(),"existing\n")
        self.assertEqual((self.root/"README.md").read_text(),"existing project")
        self.assertIn("/runtime/",(self.root/".aserf/.gitignore").read_text())
    def test_ignore_boundary_tampered(self):
        initialize(self.root,self.registry)
        (self.root/".aserf/.gitignore").write_text("changed")
        with self.assertRaises(Integrity):Project.open(self.root,self.registry)
