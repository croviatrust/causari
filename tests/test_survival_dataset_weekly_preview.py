import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import survival_dataset_weekly_preview as p

def enc(v): return json.dumps(v).encode()
def blob(path, data):
    return {"rfilename":path,"size":len(data),"blobId":hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()}

class Tests(unittest.TestCase):
    def setUp(self):
        self.parent='a'*40
        self.man={"schema":p.SCHEMA,"reports":["2026/14","2026/15"],"latest":"2026/15","rows":{"reports":2}}
        self.report={"id":"2026/15","repositories":[{"audit_file":"repos/a.json"}]}
        self.current=enc(self.report)
        self.mpath="manifest.json"
        self.rpath="raw/2026/15/report.json"
        self.files=[blob(self.mpath,enc(self.man)),blob(self.rpath,self.current),blob("raw/2026/14/report.json",b"x"),blob("raw/2026/15/repos/a.json",b"x")]
        self.table_paths = ("data/reports.jsonl", "data/repositories.jsonl", "data/agents.jsonl")
        self.files.extend(blob(path, b"{}\n") for path in self.table_paths)
        self.head_calls=0
        self.change=False
        self.source_change=False
        self.source_calls=0
        self.latest=self.current
        self.dated={self.report['id']:self.current}
    def fetch(self,url):
        if url==p.INFO:
            self.head_calls+=1
            return enc({"sha":"b"*40 if self.change and self.head_calls>1 else self.parent})
        if url==f"{p.INFO}/revision/{self.parent}?blobs=true": return enc({"sha":self.parent,"siblings":self.files})
        if url==f"{p.RESOLVE}/{self.parent}/{self.mpath}": return enc(self.man)
        if url==f"{p.RESOLVE}/{self.parent}/{self.rpath}": return self.current
        if url==f"{p.SITE}/latest.json":
            self.source_calls+=1
            return b"changed" if self.source_change and self.source_calls>1 else self.latest
        for k,b in self.dated.items():
            if url==f"{p.SITE}/{k}/report.json": return b
        raise AssertionError("Unexpected URL or history download")
    def test_in_sync(self):
        r=p.run(self.fetch); self.assertEqual(r["status"],"in_sync"); self.assertFalse(r["published"])
    def test_new(self):
        self.latest=enc({"id":"2026/16","repositories":[{"audit_file":"repos/a.json"}]}); self.dated["2026/16"]=self.latest
        self.assertEqual(p.run(self.fetch)["status"],"new_report_needs_review")
    def test_derived_table_missing(self):
        full_inventory = self.files[:]
        for path in self.table_paths:
            with self.subTest(path=path):
                self.files = [item for item in full_inventory if item["rfilename"] != path]
                with self.assertRaisesRegex(ValueError, "missing derived table: " + path):
                    p.run(self.fetch)

    def test_new_report_with_missing_derived_table(self):
        self.latest = enc({"id":"2026/16","repositories":[{"audit_file":"repos/a.json"}]})
        self.dated["2026/16"] = self.latest
        full_inventory = self.files[:]
        for path in self.table_paths:
            with self.subTest(path=path):
                self.files = [item for item in full_inventory if item["rfilename"] != path]
                with self.assertRaisesRegex(ValueError, "missing derived table: " + path):
                    p.run(self.fetch)

    def test_historic_missing(self): self.files.pop(2); self.assertRaises(ValueError,p.run,self.fetch)
    def test_audit_missing(self): self.files.pop(3); self.assertRaises(ValueError,p.run,self.fetch)
    def test_manifest_digest(self): self.man["latest"]="2026/14"; self.assertRaises(ValueError,p.run,self.fetch)
    def test_report_digest(self): self.current=b"changed"; self.assertRaises(ValueError,p.run,self.fetch)
    def test_same_id_changed(self): self.latest=enc({"id":"2026/15","repositories":[]}); self.assertRaises(ValueError,p.run,self.fetch)
    def test_old_site_changed(self): self.dated["2026/15"]=b"changed"; self.assertRaises(ValueError,p.run,self.fetch)
    def test_latest_date_mismatch(self): self.latest=enc({"id":"2026/16"}); self.dated["2026/16"]=b"wrong"; self.assertRaises(ValueError,p.run,self.fetch)
    def test_source_regressed(self): self.latest=enc({"id":"2026/14"}); self.assertRaises(ValueError,p.run,self.fetch)
    def test_head_changed(self): self.change=True; self.assertRaises(ValueError,p.run,self.fetch)
    def test_source_changed(self): self.source_change=True; self.assertRaises(ValueError,p.run,self.fetch)
    def test_duplicate_path(self): self.files.append(copy.deepcopy(self.files[0])); self.assertRaises(ValueError,p.run,self.fetch)
    def test_invalid_ref(self): self.latest=enc({"id":"2026/16","repositories":[{"audit_file":"../x"}]}); self.assertRaises(ValueError,p.run,self.fetch)
    def test_lfs_identity(self):
        item=blob("x", b"pointer"); item["lfs"]={"size":3,"sha256":hashlib.sha256(b"abc").hexdigest()}
        self.assertTrue(p.ident(b"abc",item)); self.assertFalse(p.ident(b"def",item))
