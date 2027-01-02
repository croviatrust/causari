"""Offline regression tests for detached historical report publication state."""
import copy, contextlib, hashlib, io, json, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import zenodo_deposit as z
CONCEPT="10.5281/zenodo.22863965"
BACKFILL="10.5281/zenodo.25877623"
REC={"doi":"10.5281/zenodo.25877624","concept_doi":BACKFILL,"series_concept_doi":CONCEPT,
     "html":"https://zenodo.org/records/25877624","id":25877624,"version":"#15","revision":1,
     "sandbox":False,"content_sha256":"463a48ed2f630c0853cbe5e707c290fd4a3c8bf1dddecdeed6d345547c9f65d1",
     "published_at":"2027-01-01T21:04:33Z"}
PRIMARY={"concept_doi":CONCEPT,"concept_id":22863966,"reports":{
 "2026/16":{"doi":"10.5281/zenodo.25726374","concept_doi":CONCEPT,"id":25726374,"published_at":"2027-01-01T20:40:25Z"}},
 "historical_backfills":{"2026/15":REC}}
F={"schema":"causari.survival_report.v1","id":"2026/15","number":15,"doi":REC["doi"],"concept_doi":BACKFILL,
   "zenodo":{"record_id":REC["id"],"record_url":REC["html"],"version":"#15","sandbox":False,"historical_backfill":True}}
# Synthetic fixture hash, deliberately distinct from actual report bytes.
REC["report_json_sha256"]=hashlib.sha256((json.dumps({**F,"doi":None,"concept_doi":None,"zenodo":None},indent=1,ensure_ascii=False)+"\n").encode()).hexdigest()
class Historical(unittest.TestCase):
 def setUp(self):self.env=copy.deepcopy(PRIMARY);self.f=copy.deepcopy(F)
 def test_parent(self):self.assertEqual(z._parent_for_new_version(self.env),25726374)
 def test_legacy_state(self):
  self.env.pop("historical_backfills");self.assertEqual(z._parent_for_new_version(self.env),25726374)
 def test_mixed_concept(self):
  self.env["reports"]["2026/15"]=self.env["historical_backfills"].pop("2026/15")
  with self.assertRaises(ValueError):z._parent_for_new_version(self.env)
 def test_duplicate_bucket(self):
  self.env["reports"]["2026/15"]=self.env["historical_backfills"]["2026/15"]
  with self.assertRaises(ValueError):z._parent_for_new_version(self.env)
 def test_wrong_series(self):
  self.env["historical_backfills"]["2026/15"]["series_concept_doi"]="wrong"
  with self.assertRaises(ValueError):z._parent_for_new_version(self.env)
 def test_same_concept_backfill(self):
  self.env["historical_backfills"]["2026/15"]["concept_doi"]=CONCEPT
  with self.assertRaises(ValueError):z._parent_for_new_version(self.env)
 def test_malformed_digest(self):
  self.env["historical_backfills"]["2026/15"]["content_sha256"]="0"*63
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_known_skip(self):self.assertEqual(z._historical_backfill(self.f,self.env,False),REC)
 def test_force(self):
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,True)
 def test_missing_state(self):
  self.env.pop("historical_backfills")
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_missing_tag_but_other_concept(self):
  self.env.pop("historical_backfills");self.f["zenodo"].pop("historical_backfill")
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_inconsistent_doi(self):
  self.f["doi"]="wrong"
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_changed_measurement_refused(self):
  self.f["aggregate"]={"surviving":0}
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_inconsistent_record(self):
  self.f["zenodo"]["record_id"]=25726374
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_same_doi_wrong_report(self):
  self.f["id"]="2026/17";self.f["concept_doi"]=CONCEPT;self.f["zenodo"].pop("historical_backfill")
  with self.assertRaises(ValueError):z._historical_backfill(self.f,self.env,False)
 def test_unrelated_report_unaffected(self):
  f={"id":"2026/17","doi":None,"concept_doi":None,"zenodo":None}
  self.assertIsNone(z._historical_backfill(f,self.env,False))
  self.assertEqual(z._parent_for_new_version(self.env),25726374)
 def cli(self,flags,expected):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);d=root/"report";d.mkdir();(d/"report.json").write_text(json.dumps(self.f))
   state=root/"state.json";state.write_text(json.dumps({"schema":"causari.zenodo_state.v1","production":self.env,"sandbox":{"concept_id":None,"concept_doi":None,"reports":{}}}))
   before=state.read_bytes();out=io.StringIO()
   with patch.object(z,"SANDBOX",False),patch.object(z,"TOKEN","synthetic-not-a-token"),patch.object(z,"http",side_effect=AssertionError("network forbidden")) as http,patch.object(z,"deposit",side_effect=AssertionError("deposit forbidden")) as dep,patch.object(z,"gather",side_effect=AssertionError("gather forbidden")) as gather,contextlib.redirect_stdout(out):
    self.assertEqual(z.main([str(d),"--state",str(state),*flags]),expected)
    http.assert_not_called();dep.assert_not_called();gather.assert_not_called()
   self.assertEqual(state.read_bytes(),before)
   result=json.loads(out.getvalue());self.assertIs(result["write_allowed"],False);return result
 def test_cli_normal_skip(self):self.assertEqual(self.cli([],0)["doi"],REC["doi"])
 def test_cli_dryrun_skip(self):self.assertTrue(self.cli(["--dry-run"],0)["skipped"])
 def test_cli_force_refused(self):self.assertIn("cannot",self.cli(["--force"],4)["error"])
 def test_cli_corrupt_state_refused(self):
  self.env["historical_backfills"]["2026/15"]["id"]=1
  self.assertIn("unconfirmed",self.cli([],4)["error"])
if __name__=="__main__":unittest.main(verbosity=2)
