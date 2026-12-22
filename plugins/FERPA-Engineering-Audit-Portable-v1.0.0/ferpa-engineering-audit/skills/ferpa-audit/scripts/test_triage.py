import json
from pathlib import Path
import tempfile
import unittest
from ferpa_triage import scan
class TriageTests(unittest.TestCase):
    def test_candidate_and_no_content(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            (p/"api.cs").write_text("var studentId = \"SYNTHETIC_TEST_VALUE\";\n[AllowAnonymous]\nvar x = FindAsync(id);\n")
            result=scan(p)
            self.assertEqual(result["verdict"],"NONE")
            self.assertEqual({x["rule_id"] for x in result["findings"]},{"T-01","T-02","T-03"})
            self.assertNotIn("SYNTHETIC_TEST_VALUE",json.dumps(result))
            self.assertEqual(result["findings"][0]["line"],1)
    def test_skip_sensitive(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); (p/".git").mkdir(); (p/".git"/"private.py").write_text("studentId")
            (p/"data").mkdir(); (p/"data"/"sample.py").write_text("studentId")
            (p/"sample.csv").write_text("studentId"); (p/"secrets.yml").write_text("studentId")
            (p/"student-records.sql").write_text("studentId")
            (p/"normal.py").write_text("pass")
            r=scan(p); self.assertEqual(r["coverage"]["files_read"],1); self.assertFalse(r["findings"])
    def test_limit(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            for n in "ab": (p/(n+".py")).write_text("studentId")
            r=scan(p,max_files=1); self.assertTrue(r["truncated_by_file_limit"]); self.assertEqual(r["coverage"]["files_read"],1)
    def test_binary_and_large(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); (p/"a.py").write_bytes(b"abc\x00"); (p/"b.py").write_text("studentId"*50)
            self.assertEqual(scan(p,max_bytes=20)["coverage"]["files_read"],0)
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as other:
            p=Path(td); outside=Path(other)/"outside.py"; outside.write_text("studentId")
            try: (p/"link.py").symlink_to(outside)
            except OSError: self.skipTest("symlinks unavailable")
            self.assertFalse(scan(p)["findings"])
if __name__=="__main__": unittest.main()
