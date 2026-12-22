import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from aserf.application.project import Project
from aserf.domain.errors import AserfError, Conflict, Denied, Integrity, Invalid
from aserf.domain.jsoncodec import canonical_bytes, loads, digest_bytes, subject_digest
from aserf.infrastructure.resources import ContractRegistry
from aserf.infrastructure.state import FilesystemState, COMMITS, STAGING, LOCK
from helpers import FrozenClock, initialize, draft

class InjectedCrash(RuntimeError):pass
class StorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.registry=ContractRegistry()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.project=initialize(self.root,self.registry)
        self.store=FilesystemState(self.project,self.registry,FrozenClock())
        self.task=draft(self.project)
    def commit(self,d=None,key="req-1",expected=None,store=None,corr="corr-1"):
        return (store or self.store).commit_draft(d or self.task,request_id=key,expected_revision=expected,correlation_id=corr)
    def txdir(self):return sorted((self.root/COMMITS).iterdir())[0]
    def test_empty_consistent(self):
        r=self.store.check();self.assertTrue(r.consistent);self.assertEqual(r.transactions,0)
    def test_commit_readback(self):
        receipt=self.commit()
        self.assertEqual(receipt.sequence,1);self.assertEqual(self.store.read_latest_draft(self.task["task_id"]),self.task)
        r=self.store.check();self.assertTrue(r.consistent);self.assertEqual(r.records,3)
    def test_immutable_revision(self):
        self.commit();prior=(self.txdir()/"draft.json").read_bytes()
        new={**self.task,"revision":2,"title":"Synthetic revision"}
        self.commit(new,"req-2",1)
        self.assertEqual((self.txdir()/"draft.json").read_bytes(),prior)
        self.assertEqual(self.store.read_latest_draft(self.task["task_id"])["revision"],2)
    def test_replay(self):
        a=self.commit();b=self.commit()
        self.assertTrue(b.replayed);self.assertEqual(a.transaction_id,b.transaction_id);self.assertEqual(self.store.check().transactions,1)
    def test_replay_old_after_revision(self):
        a=self.commit();self.commit({**self.task,"revision":2},"req-2",1)
        b=self.commit();self.assertTrue(b.replayed);self.assertEqual(a.transaction_id,b.transaction_id)
        self.assertEqual(self.store.read_latest_draft(self.task["task_id"])["revision"],2)
    def test_same_key_different_payload(self):
        self.commit()
        with self.assertRaises(Conflict):self.commit({**self.task,"title":"changed"})
    def test_same_key_different_correlation(self):
        self.commit()
        with self.assertRaises(Conflict):self.commit(corr="changed")
    def test_stale_revision(self):
        self.commit()
        with self.assertRaises(Conflict):self.commit({**self.task,"revision":2},"req-2",None)
    def test_wrong_new_revision(self):
        with self.assertRaises(Conflict):self.commit({**self.task,"revision":2})
    def test_new_record_id_for_revision(self):
        self.commit()
        with self.assertRaises(Conflict):self.commit({**self.task,"revision":2,"record_id":"new-id"},"req-2",1)
    def test_same_record_id_different_task(self):
        self.commit()
        with self.assertRaises(Conflict):self.commit(draft(self.project,rid=self.task["record_id"]),"req-2")
    def test_cross_project(self):
        with tempfile.TemporaryDirectory() as other:
            p=initialize(other,self.registry)
            with self.assertRaises(Denied):self.commit(draft(p))
    def test_non_draft_promotion_denied(self):
        with self.assertRaises(Denied):self.commit({**self.task,"state":"APPROVED"})
    def test_implement_mode_denied(self):
        with self.assertRaises(Denied):self.commit({**self.task,"mode":"IMPLEMENT"})
    def test_authority_ref_denied(self):
        with self.assertRaises(Denied):self.commit({**self.task,"actor":{"kind":"human-local","ref":"fixture","authority_ref":"approval-1"}})
    def test_unresolved_scope_ref_denied(self):
        with self.assertRaises(Denied):self.commit({**self.task,"scope_ref":"missing-scope"})
    def test_audit_minimal_and_hash_chained(self):
        self.commit();self.commit({**self.task,"revision":2},"req-2",1)
        dirs=sorted((self.root/COMMITS).iterdir())
        a=loads((dirs[0]/"event.json").read_bytes());b=loads((dirs[1]/"event.json").read_bytes())
        self.assertEqual(a["digest"],b["previous_digest"])
        self.assertEqual(b["digest"],subject_digest(b,"digest"))
        self.assertNotIn(self.task["title"],(dirs[0]/"event.json").read_text())
    def test_tampered_record(self):
        self.commit();p=self.txdir()/"draft.json";p.write_bytes(p.read_bytes()+b" ")
        self.assertFalse(self.store.check().consistent)
        with self.assertRaises(Integrity):self.store.read_latest_draft(self.task["task_id"])
    def test_missing_record(self):
        self.commit();(self.txdir()/"event.json").unlink()
        self.assertFalse(self.store.check().consistent)
    def test_broken_reference_even_recomputed_hash(self):
        self.commit();d=self.txdir();e=loads((d/"event.json").read_bytes())
        e["payload_ref"]="missing-record";e["digest"]=subject_digest(e,"digest")
        raw=canonical_bytes(e);(d/"event.json").write_bytes(raw)
        tx=loads((d/"manifest.json").read_bytes());item=tx["record_entries"][1]
        item["digest"]=digest_bytes(raw);item["size_bytes"]=len(raw)
        tx["commit_digest"]=subject_digest(tx,"commit_digest");(d/"manifest.json").write_bytes(canonical_bytes(tx))
        self.assertFalse(self.store.check().consistent)
    def test_unexpected_file(self):
        self.commit();(self.txdir()/"extra").write_text("synthetic")
        self.assertFalse(self.store.check().consistent)
    def test_limit_not_pass(self):
        self.commit();r=self.store.check(max_records=2)
        self.assertFalse(r.consistent);self.assertIsNone(r.records)
    def test_prepublication_interruptions(self):
        for point in ("after_stage","after_records","before_publish"):
            with self.subTest(point=point),tempfile.TemporaryDirectory() as root:
                p=initialize(root,self.registry);original=draft(p)
                baseline=FilesystemState(p,self.registry,FrozenClock())
                baseline.commit_draft(original,request_id="first",expected_revision=None,correlation_id="corr")
                def hit(where):
                    if where==point:raise InjectedCrash()
                failing=FilesystemState(p,self.registry,FrozenClock(),failure_hook=hit)
                with self.assertRaises(InjectedCrash):
                    failing.commit_draft({**original,"revision":2},request_id="next",expected_revision=1,correlation_id="corr")
                self.assertEqual(baseline.read_latest_draft(original["task_id"])["revision"],1)
                check=baseline.check();self.assertFalse(check.consistent);self.assertEqual(check.transactions,1);self.assertEqual(check.pending_stages,1)
                with self.assertRaises(Conflict):
                    baseline.commit_draft({**original,"revision":2},request_id="next",expected_revision=1,correlation_id="corr")
    def test_postpublication_interruption_replay(self):
        def hit(point):
            if point=="after_publish":raise InjectedCrash()
        crashing=FilesystemState(self.project,self.registry,FrozenClock(),failure_hook=hit)
        with self.assertRaises(InjectedCrash):self.commit(store=crashing)
        r=self.commit();self.assertTrue(r.replayed);self.assertEqual(self.store.check().transactions,1)
    def test_lock_conflict_and_no_stealing(self):
        entered=threading.Event();release=threading.Event()
        def hit(point):
            if point=="after_stage":entered.set();release.wait(10)
        first=FilesystemState(self.project,self.registry,FrozenClock(),failure_hook=hit)
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(self.commit,store=first)
            try:
                self.assertTrue(entered.wait(10))
                with self.assertRaises(Conflict) as ex:self.commit(key="other")
                self.assertEqual(ex.exception.code,"LOCK_CONFLICT")
            finally:release.set()
            self.assertEqual(future.result(timeout=10).sequence,1)
        self.assertTrue(self.store.check().consistent)
    def test_real_abrupt_process_exit(self):
        self.commit()
        child_code="""import os,sys
from aserf.application.project import Project
from aserf.infrastructure.resources import ContractRegistry
from aserf.infrastructure.state import FilesystemState
from aserf.domain.jsoncodec import loads
r=ContractRegistry();p=Project.open(sys.argv[1],r)
draft=loads(sys.stdin.buffer.read())
def fault(point):
    if point=='before_publish':os._exit(37)
FilesystemState(p,r,failure_hook=fault).commit_draft(draft,request_id='req-2',expected_revision=1,correlation_id='corr-1')
"""
        child=subprocess.run([sys.executable,"-c",child_code,str(self.root)],input=canonical_bytes({**self.task,"revision":2}),capture_output=True,timeout=20)
        self.assertEqual(child.returncode,37,child.stderr.decode(errors="replace"))
        report=self.store.check()
        self.assertFalse(report.consistent);self.assertTrue(report.lock_present);self.assertEqual(report.pending_stages,1);self.assertEqual(report.transactions,1)
        self.assertEqual(self.store.read_latest_draft(self.task["task_id"])["revision"],1)
        with self.assertRaises(Conflict):self.commit({**self.task,"revision":2},"req-2",1)
    def test_state_check_read_only(self):
        self.commit()
        old={str(p.relative_to(self.root)):p.read_bytes() for p in (self.root/".aserf").rglob("*") if p.is_file()}
        self.assertTrue(self.store.check().consistent)
        new={str(p.relative_to(self.root)):p.read_bytes() for p in (self.root/".aserf").rglob("*") if p.is_file()}
        self.assertEqual(old,new)

    def test_updated_before_created_rejected(self):
        with self.assertRaises(Invalid):self.commit({**self.task,"updated_at":"2025-12-20T18:30:00Z"})
    def test_updated_revision_timestamp_monotonic(self):
        first={**self.task,"updated_at":"2026-12-21T18:30:00Z"}
        self.commit(first)
        with self.assertRaises(Conflict):self.commit({**self.task,"revision":2},"req-2",1)
