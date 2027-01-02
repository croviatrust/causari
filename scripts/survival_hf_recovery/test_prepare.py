import copy, hashlib, json, unittest, tempfile
from pathlib import Path
import prepare as p

class Recovery(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.plan,cls.data,cls.inv=p.make()
  cls.baseline=p.ROOT/'baseline'
  cls.tables={k:(cls.baseline/v).read_bytes() for k,v in p.TABLES.items()}
  cls.attrs=(cls.baseline/'.gitattributes').read_bytes()
 def validate(self,plan=None,data=None,inv=None):
  return p.validate_plan(plan if plan is not None else self.plan,data if data is not None else self.data,inv if inv is not None else self.inv,self.tables,self.attrs)
 def reject(self,fn):
  with self.assertRaises((ValueError,KeyError,TypeError)): fn()
 def plan_mutation(self,func):
  x=copy.deepcopy(self.plan);func(x);self.reject(lambda:self.validate(x))
 def test_valid(self):self.assertTrue(self.validate())
 def test_counts(self):
  self.assertEqual(self.plan['rows_after'],{'reports':16,'repositories':897,'agents':241})
  self.assertEqual(len(self.data),69)
  self.assertEqual(self.plan['deletions'],[])
  self.assertEqual(sum(x.startswith('raw/') for x in self.data),62)
 def test_preserve_raw_exact_inventory(self):
  self.assertEqual(len(self.inv),858)
  old={x for x in self.inv if x.startswith('raw/')}
  self.assertEqual(len(old),852);self.assertFalse(old&self.data.keys())
  self.assertEqual(self.plan['historical_unreferenced_paths_preserved'],['raw/2026/02/repos/All-Hands-AI__OpenHands.json'])
 def test_old_tables_identical_prefix(self):
  for k,v in p.TABLES.items():self.assertTrue(self.data[v].startswith(self.tables[k]))
 def test_data15_unchanged(self):
  self.assertEqual(p.parse_lines(self.data[p.TABLES['reports']])[-2],p.parse_lines(self.tables['reports'])[-1])
  self.assertIsNone(p.parse_lines(self.tables['reports'])[-1]['doi'])
 def test_doi_sidecar(self):
  s=json.loads(self.data[p.SIDE]);self.assertEqual(s['historical_backfill']['doi'],'10.5281/zenodo.25877624')
  self.assertEqual(s['historical_backfill']['raw_sha256'],p.REPORT_HASHES['report15-original'])
  self.assertEqual(s['historical_backfill']['canonical_report_sha256'],p.REPORT_HASHES['report15-canonical'])
  self.assertEqual(s['report16']['raw_sha256'],p.REPORT_HASHES['report16-canonical'])
  self.assertEqual(s['report16']['original_zenodo_report_sha256'],p.REPORT_HASHES['report16-original'])
 def test_new_report_values(self):
  r=p.parse_lines(self.data[p.TABLES['reports']])[-1]
  self.assertEqual((r['number'],r['repositories_aggregated'],r['repositories_not_aggregated'],r['ai_tagged_commits'],r['introduced'],r['surviving']),(16,59,2,101135,50832100,26371990))
 def test_readme_front_matter_preserved(self):
  old=(self.baseline/'README.md').read_bytes().split(b'---',2)[:2]
  new=self.data['README.md'].split(b'---',2)[:2];self.assertEqual(old,new)
  self.assertIn(b'metadata/doi-revisions.json',self.data['README.md'])
 def test_parent_changed(self):self.plan_mutation(lambda x:x.update(parent='0'*40))
 def test_force_write_rejected(self):self.plan_mutation(lambda x:x.update(write_allowed=True))
 def test_deletion_rejected(self):self.plan_mutation(lambda x:x['deletions'].append('raw/2026/15/report.json'))
 def test_duplicate_op_rejected(self):self.plan_mutation(lambda x:x['operations'].append(x['operations'][0]))
 def test_omitted_op_rejected(self):self.plan_mutation(lambda x:x['operations'].pop())
 def test_unexpected_path_rejected(self):self.plan_mutation(lambda x:x['operations'][0].update(path='unrelated.txt'))
 def test_existing_raw_rejected(self):self.plan_mutation(lambda x:next(o for o in x['operations'] if o['path'].startswith('raw/')).update(path='raw/2026/15/report.json'))
 def test_missing_inventory_rejected(self):
  inv=dict(self.inv);inv.pop('raw/2026/15/report.json')
  self.reject(lambda:self.validate(inv=inv))
 def test_changed_projection_parent(self):self.plan_mutation(lambda x:next(o for o in x['operations'] if o['path']=='manifest.json')['old'].update(oid='0'*40))
 def test_candidate_changed_bytes(self):
  data=dict(self.data);data['manifest.json']+=b' '
  self.reject(lambda:self.validate(data=data))
 def test_old_rows_rewritten_even_with_new_digest(self):
  data=dict(self.data);key=p.TABLES['reports'];data[key]=data[key].replace(b'"doi":null',b'"doi":"bad"',1)
  plan=copy.deepcopy(self.plan);next(o for o in plan['operations'] if o['path']==key).update(size=len(data[key]),sha256=p.sha(data[key]))
  self.reject(lambda:self.validate(plan,data))
 def test_raw_16_altered_even_with_new_digest(self):
  data=dict(self.data);key='raw/2026/16/report.json';data[key]+=b' '
  plan=copy.deepcopy(self.plan);next(o for o in plan['operations'] if o['path']==key).update(size=len(data[key]),sha256=p.sha(data[key]))
  self.reject(lambda:self.validate(plan,data))
 def test_attributes_history_rewritten(self):
  data=dict(self.data);data['.gitattributes']=b'# changed\n'+data['.gitattributes']
  plan=copy.deepcopy(self.plan);next(o for o in plan['operations'] if o['path']=='.gitattributes').update(size=len(data['.gitattributes']),sha256=p.sha(data['.gitattributes']))
  self.reject(lambda:self.validate(plan,data))
 def test_wrong_lfs_rule(self):self.plan_mutation(lambda x:x['lfs_new_paths'].pop())
 def test_measurement_change_rejected(self):
  old=(p.ROOT/'input/report15-zenodo.json').read_bytes();new=json.loads((p.ROOT/'input/report15-canonical.json').read_bytes());new['aggregate']['surviving']+=1
  self.reject(lambda:p.projection_only(old,p.enc(new),p.HIST,'10.5281/zenodo.25877624','10.5281/zenodo.25877623'))
 def test_unexpected_doi_rejected(self):
  old=(p.ROOT/'input/report15-zenodo.json').read_bytes();new=json.loads((p.ROOT/'input/report15-canonical.json').read_bytes());new['concept_doi']='10.5281/zenodo.22863965'
  self.reject(lambda:p.projection_only(old,p.enc(new),p.HIST,'10.5281/zenodo.25877624','10.5281/zenodo.25877623'))
 def test_inventory_mismatch(self):
  tree=json.loads((self.baseline/'hf-tree.json').read_bytes());s=json.loads((self.baseline/'hf-siblings.json').read_bytes());self.reject(lambda:p.inventory(tree,s[:-1]))
 def test_no_cli_publisher(self):
  import subprocess
  r=subprocess.run(['python','-B',str(p.ROOT/'prepare.py'),'push','not-used'],capture_output=True)
  self.assertNotEqual(r.returncode,0)
 def test_staged_candidate_check(self):self.assertEqual(p.check(p.ROOT/'candidate'),self.plan)
if __name__=='__main__':unittest.main(verbosity=2)
