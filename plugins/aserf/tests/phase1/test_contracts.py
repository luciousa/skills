import json
import unittest
from pathlib import Path
from unittest.mock import patch
from aserf.domain.errors import Invalid, Denied, Integrity
from aserf.domain.jsoncodec import loads, canonical_bytes, digest, digest_bytes, subject_digest
from aserf.domain.models import JsonRecord, Mode, State, Risk
from aserf.infrastructure.resources import ContractRegistry
from aserf.application.service import envelope, make_result

ROOT=Path(__file__).resolve().parents[2]
FIX=ROOT/"fixtures"

class StrictJsonTests(unittest.TestCase):
    def test_duplicate_key(self):
        with self.assertRaises(Invalid):loads('{"a":1,"a":2}')
    def test_nested_duplicate_key(self):
        with self.assertRaises(Invalid):loads('{"a":{"b":1,"b":2}}')
    def test_float(self):
        with self.assertRaises(Invalid):loads('{"a":1.2}')
    def test_exponent(self):
        with self.assertRaises(Invalid):loads('{"a":1e3}')
    def test_nan_infinity(self):
        for raw in ('NaN','Infinity','-Infinity'):
            with self.subTest(raw=raw),self.assertRaises(Invalid):loads(raw)
    def test_non_utf8(self):
        with self.assertRaises(Invalid):loads(b'\xff')
    def test_surrogate(self):
        with self.assertRaises(Invalid):loads(r'{"a":"\ud800"}')
    def test_depth(self):
        with self.assertRaises(Invalid):loads("["*67+"0"+"]"*67)
    def test_capacity(self):
        with self.assertRaises(Invalid):loads('{"a":1}',max_bytes=4)
    def test_golden_digest(self):
        fixture=json.loads((FIX/"canonical-digest.json").read_text())
        self.assertEqual(canonical_bytes(fixture["subject"]).decode(),fixture["canonical_utf8_text"])
        self.assertEqual(digest(fixture["subject"]),fixture["digest"])
    def test_sorted_keys(self):
        self.assertEqual(digest({"b":1,"a":True}),digest({"a":True,"b":1}))
    def test_raw_byte_hash_distinction(self):
        self.assertNotEqual(digest_bytes(b"file\n"),digest_bytes(b"file\r\n"))
    def test_subject_digest_excludes_only_own_field(self):
        self.assertEqual(subject_digest({"a":1,"digest":"x"},"digest"),digest({"a":1}))
        self.assertNotEqual(subject_digest({"a":2,"digest":"x"},"digest"),digest({"a":1}))
    def test_canonical_float_rejected(self):
        with self.assertRaises(Invalid):canonical_bytes({"n":2.0})
    def test_json_record_immutable(self):
        r=JsonRecord.create({"a":[1]});r.as_dict()["a"].append(2)
        self.assertEqual(r.as_dict(),{"a":[1]})
    def test_enum_values(self):
        self.assertEqual(Mode.PLAN_ONLY,"PLAN_ONLY")
        self.assertEqual(State.CREATED,"CREATED")
        self.assertEqual(Risk.R1,"R1")

class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=ContractRegistry()
    def test_all_positive_record_fixtures(self):
        for p in sorted((FIX/"positive").glob("*.json")):
            x=json.loads(p.read_text())
            with self.subTest(p=p.name):self.r.validate(x["schema_name"],x["data"])
    def test_all_negative_record_fixtures(self):
        for p in sorted((FIX/"negative").glob("*.json")):
            x=json.loads(p.read_text())
            with self.subTest(p=p.name),self.assertRaises(Invalid):self.r.validate(x["schema_name"],x["data"])
    def test_all_tool_payload_shapes(self):
        entries=json.loads((FIX/"tool-payload-shapes.json").read_text())["entries"]
        for case in entries:
            with self.subTest(tool=case["tool_id"]):
                e=self.r.entry(case["tool_id"])
                req=envelope(e["id"],case["args"],project_id="11111111-1111-4111-8111-111111111111")
                req["task_id"]="22222222-2222-4222-8222-222222222222";req["expected_task_revision"]=1
                typed=self.r.validate_request(req)
                self.assertEqual(typed.tool_id,e["id"])
                self.r.validate_result(make_result(req,data=case["success_data"]).as_dict())
    def test_all_tool_unknown_args(self):
        cases=json.loads((FIX/"tool-payload-shapes.json").read_text())["entries"]
        for x in cases:
            with self.subTest(tool=x["tool_id"]),self.assertRaises(Invalid):
                self.r._validate(self.r.entry(x["tool_id"])["args_schema"],{**x["args"],"unknown_arg":True})
    def test_bad_tool_success_payload(self):
        req=envelope("doctor",{})
        with self.assertRaises(Invalid):self.r.validate_result(make_result(req,data={"bogus":True}).as_dict())
    def test_unknown_tool(self):
        with self.assertRaises(Denied):self.r.validate_request(envelope("arbitrary.shell",{}))
    def test_required_project(self):
        with self.assertRaises(Invalid):self.r.validate_request(envelope("state.check",{}))
    def test_required_task(self):
        with self.assertRaises(Invalid):self.r.validate_request(envelope("task.transition",{"target_state":"PLANNING","reason":"fixture"},project_id="11111111-1111-4111-8111-111111111111"))
    def test_malformed_format(self):
        for definition,v in [('uuid','not-a-uuid'),('timestamp','2026-13-20T00:00:00Z'),('timestamp','2026-12-20'),('digest','sha256:bad')]:
            with self.subTest(definition=definition,v=v),self.assertRaises(Invalid):self.r.validate_common(definition,v)
    def test_offline_remote_ref_rejection(self):
        with patch("socket.socket.connect",side_effect=AssertionError("Network attempted")):
            with self.assertRaises(Integrity):self.r._validate({"$ref":"https://example.invalid/schema"}, {})
    def test_catalog_copy_isolated(self):
        x=self.r.entry("doctor");x["id"]="changed"
        self.assertEqual(self.r.entry("doctor")["id"],"doctor")
