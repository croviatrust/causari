import json,unittest
import prepare as p
import readiness as r
class Readiness(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.plan=json.loads((p.ROOT/'candidate/plan.json').read_bytes())
  b=p.ROOT/'baseline';i=p.ROOT/'input'
  cls.responses={r.BASE:p.enc({'sha':p.PARENT}),r.BASE+'/tree/'+p.PARENT+'?recursive=true&expand=false':(b/'hf-tree.json').read_bytes(),r.BASE+'/revision/'+p.PARENT:p.enc({'sha':p.PARENT,'siblings':json.loads((b/'hf-siblings.json').read_bytes())}),r.SITE+'2026/15/report.json':(i/'report15-canonical.json').read_bytes(),r.SITE+'2026/16/report.json':(i/'report16-canonical.json').read_bytes(),r.SITE+'latest.json':(i/'report16-canonical.json').read_bytes(),'https://api.github.com/repos/croviatrust/causari/pulls/117':p.enc({'merged':True,'head':{'sha':p.GITHUB15}})}
 def run_case(self,changes=None):
  ans=dict(self.responses);ans.update(changes or {})
  return r.checks(self.plan,lambda url:ans[url])
 def test_every_check_passes_but_no_write(self):
  v=self.run_case();self.assertTrue(v['ready_for_separate_review']);self.assertFalse(v['write_allowed'])
 def test_old_15_site(self):
  v=self.run_case({r.SITE+'2026/15/report.json':(p.ROOT/'input/report15-zenodo.json').read_bytes()});self.assertFalse(v['ready_for_separate_review'])
 def test_unmerged_15(self):
  v=self.run_case({'https://api.github.com/repos/croviatrust/causari/pulls/117':p.enc({'merged':False,'head':{'sha':p.GITHUB15}})});self.assertFalse(v['ready_for_separate_review'])
 def test_mismatch_latest(self):self.assertFalse(self.run_case({r.SITE+'latest.json':b'{}'})['ready_for_separate_review'])
 def test_incomplete_inventory(self):self.assertFalse(self.run_case({r.BASE+'/tree/'+p.PARENT+'?recursive=true&expand=false':b'[]'})['ready_for_separate_review'])
 def test_parent_moved(self):self.assertFalse(self.run_case({r.BASE:p.enc({'sha':'0'*40})})['ready_for_separate_review'])
 def test_parent_moves_between_reads(self):
  n=0
  def fetch(url):
   nonlocal n
   if url==r.BASE:
    n+=1
    if n==2:return p.enc({'sha':'0'*40})
   return self.responses[url]
  self.assertFalse(r.checks(self.plan,fetch)['ready_for_separate_review'])
if __name__=='__main__':unittest.main()
