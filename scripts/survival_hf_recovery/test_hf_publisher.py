import copy, hashlib, json, os, socket, tempfile, unittest
from pathlib import Path
from types import MappingProxyType,SimpleNamespace
from unittest.mock import patch
import prepare as p
import hf_publisher as h
import readiness as r
NEW='1'*40
OTHER='2'*40
class FakeAdd:
 def __init__(self,path_in_repo,path_or_fileobj):
  self.path_in_repo=path_in_repo;self.path_or_fileobj=path_or_fileobj
class FakeHub:
 endpoint='https://huggingface.co'
 def __init__(self,c,new_inventory,checks):
  self.c=c;self.newinv=copy.deepcopy(new_inventory);self.oldinv=c.inventory
  self.checks=dict(checks);self.head=h.PARENT;self.calls=[];self.mode='normal';self.history_override=None
  self.corrupt_download=None;self.head_reads_after=0;self.move_after_verification=False
 def payload(self,v):return p.enc(v)
 def get(self,url):
  if url==h.BASE:
   if self.head==NEW:
    self.head_reads_after+=1
    if self.move_after_verification and self.head_reads_after>=2:self.head=OTHER
   return self.payload({'sha':self.head})
  if url in self.checks:return self.checks[url]
  for rev,files in [(h.PARENT,self.oldinv),(NEW,self.newinv)]:
   if url==h.BASE+'/tree/'+rev+'?recursive=true&expand=false':
    return self.payload([{'path':k,'type':'file',**v} for k,v in files.items()])
   if url==h.BASE+'/revision/'+rev:return self.payload({'sha':rev,'siblings':[{'rfilename':k} for k in files]})
  if url==h.BASE+'/commits/'+NEW:
   return self.payload(self.history_override or [{'id':NEW,'title':h.COMMIT_TITLE},{'id':h.PARENT,'title':'old head'}])
  if url.startswith(h.RESOLVE+NEW+'/'):
   path=url[len(h.RESOLVE+NEW+'/'):]
   if path==self.corrupt_download:return self.c.files[path]+b'!'
   return self.c.files[path]
  raise AssertionError('unexpected public query')
 def create_commit(self,**kwargs):
  self.calls.append(kwargs)
  assert kwargs['repo_id']==h.REPO and kwargs['repo_type']=='dataset' and kwargs['revision']=='main'
  assert kwargs['parent_commit']==h.PARENT and kwargs['create_pr'] is False
  assert kwargs['run_as_future'] is False and kwargs['commit_message']==h.COMMIT_TITLE and kwargs['num_threads']==1
  assert len(kwargs['operations'])==69
  assert {o.path_in_repo for o in kwargs['operations']}==set(self.c.files)
  assert all(o.path_or_fileobj==self.c.files[o.path_in_repo] for o in kwargs['operations'])
  if self.mode=='race':self.head=OTHER;raise RuntimeError('parent moved')
  if self.mode=='timeout_before':raise TimeoutError('no commit response')
  self.head=NEW
  if self.mode=='timeout_after':raise TimeoutError('response lost after apply')
  if self.mode=='invalid_response':return SimpleNamespace(oid=None)
  if self.mode=='wrong_response':return SimpleNamespace(oid=OTHER)
  return SimpleNamespace(oid=NEW)
class Publisher(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=h.load_reviewed()
  cls.new=cls.c.inventory
  for path,b in cls.c.files.items():
   if path in cls.c.plan['lfs_new_paths']:
    cls.new[path]={'oid':'a'*40,'size':len(b),'lfs':{'oid':p.sha(b),'size':len(b),'pointerSize':132}}
   else:cls.new[path]={'oid':p.gitblob(b),'size':len(b)}
  i=p.ROOT/'input'
  cls.checks={r.SITE+'2026/15/report.json':(i/'report15-canonical.json').read_bytes(),r.SITE+'2026/16/report.json':(i/'report16-canonical.json').read_bytes(),r.SITE+'latest.json':(i/'report16-canonical.json').read_bytes(),'https://api.github.com/repos/croviatrust/causari/pulls/117':p.enc({'merged':True,'head':{'sha':p.GITHUB15}})}
  cls.net=patch('socket.socket.connect',side_effect=AssertionError('network disabled in test'));cls.net.start()
 @classmethod
 def tearDownClass(cls):cls.net.stop()
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.receipt=Path(self.tmp.name)/'attempt.json'
  self.hub=FakeHub(self.c,self.new,self.checks)
  self.adapter=h.HubCommitAdapter(self.hub,FakeAdd)
 def submit(self,**kw):
  return h.submit_once(self.c,self.hub.get,self.adapter,self.receipt,approved_plan_sha=kw.get('approved_plan_sha',h.REVIEW_PLAN_SHA))
 def test_success_and_one_commit(self):
  v=self.submit();self.assertEqual(v['state'],'verified');self.assertEqual(v['checked_changed_files'],69);self.assertEqual(v['preserved_historical_raw'],852);self.assertEqual(len(self.hub.calls),1)
  self.assertEqual(json.loads(self.receipt.read_bytes())['state'],'verified')
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),1)
 def test_approval_wrong_digest(self):
  with self.assertRaises(h.Refused):self.submit(approved_plan_sha='bad')
  self.assertEqual(len(self.hub.calls),0);self.assertFalse(self.receipt.exists())
 def test_parent_moved_preflight(self):
  self.hub.head=OTHER
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),0)
 def test_old_15_site(self):
  self.hub.checks[r.SITE+'2026/15/report.json']=(p.ROOT/'input/report15-zenodo.json').read_bytes()
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),0)
 def test_old_latest(self):
  self.hub.checks[r.SITE+'latest.json']=b'{}'
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),0)
 def test_parent_inventory_changed(self):
  self.hub.oldinv['raw/2026/15/report.json']['oid']='0'*40
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),0)
 def test_parent_race(self):
  self.hub.mode='race'
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  self.assertEqual(len(self.hub.calls),1);self.assertTrue(self.receipt.exists())
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),1)
 def test_timeout_before(self):
  self.hub.mode='timeout_before'
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  result=h.reconcile_readonly(self.c,self.hub.get,self.receipt)
  self.assertEqual(result['state'],'not_confirmed_head_unchanged');self.assertFalse(result['retry_allowed'])
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),1)
 def test_timeout_after(self):
  self.hub.mode='timeout_after'
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  result=h.reconcile_readonly(self.c,self.hub.get,self.receipt)
  self.assertEqual(result['state'],'reconciled_verified_state');self.assertFalse(result['write_allowed']);self.assertEqual(len(self.hub.calls),1)
 def test_invalid_response(self):
  self.hub.mode='invalid_response'
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  self.assertEqual(h.reconcile_readonly(self.c,self.hub.get,self.receipt)['state'],'reconciled_verified_state')
  self.assertEqual(len(self.hub.calls),1)
 def test_wrong_response(self):
  self.hub.mode='wrong_response'
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  with self.assertRaises(h.Refused):h.reconcile_readonly(self.c,self.hub.get,self.receipt)
  self.assertEqual(len(self.hub.calls),1)
 def test_missing_historical_object(self):
  self.hub.newinv.pop('raw/2026/02/repos/All-Hands-AI__OpenHands.json')
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  self.assertEqual(len(self.hub.calls),1)
 def test_changed_historical_object(self):
  self.hub.newinv['raw/2026/15/report.json']['oid']='3'*40
  with self.assertRaises(h.ReconciliationRequired):self.submit()
 def test_extra_file(self):
  self.hub.newinv['unplanned.txt']={'oid':'4'*40,'size':2}
  with self.assertRaises(h.ReconciliationRequired):self.submit()
 def test_wrong_lfs_digest(self):
  key=self.c.plan['lfs_new_paths'][0];self.hub.newinv[key]['lfs']['oid']='3'*64
  with self.assertRaises(h.ReconciliationRequired):self.submit()
 def test_readback_corrupt(self):
  self.hub.corrupt_download='data/reports.jsonl'
  with self.assertRaises(h.ReconciliationRequired):self.submit()
  self.assertEqual(json.loads(self.receipt.read_bytes())['state'],'verification_incomplete_no_retry')
 def test_wrong_history_title(self):
  self.hub.history_override=[{'id':NEW,'title':'other update'},{'id':h.PARENT,'title':'old'}]
  with self.assertRaises(h.ReconciliationRequired):self.submit()
 def test_wrong_history_predecessor(self):
  self.hub.history_override=[{'id':NEW,'title':h.COMMIT_TITLE},{'id':OTHER,'title':'unrelated'}]
  with self.assertRaises(h.ReconciliationRequired):self.submit()
 def test_concurrent_main_move_during_verification(self):
  self.hub.move_after_verification=True
  with self.assertRaises(h.ReconciliationRequired):self.submit()
 def test_plan_changed(self):
  other=h.Candidate(self.c.plan_bytes+b' ',self.c.inventory_bytes,self.c.files)
  with self.assertRaises(h.Refused):h.validate_candidate(other)
 def test_payload_changed(self):
  data=dict(self.c.files);data['manifest.json']+=b' '
  other=h.Candidate(self.c.plan_bytes,self.c.inventory_bytes,MappingProxyType(data))
  with self.assertRaises(h.Refused):h.validate_candidate(other)
 def test_incomplete_candidate(self):
  data=dict(self.c.files);data.pop('metadata/doi-revisions.json')
  with self.assertRaises(h.Refused):h.validate_candidate(h.Candidate(self.c.plan_bytes,self.c.inventory_bytes,data))
 def test_adapter_wrong_target(self):
  with self.assertRaises(h.Refused):self.adapter.create_once('other/repository',h.PARENT,(),h.COMMIT_TITLE)
  self.assertEqual(len(self.hub.calls),0)
 def test_adapter_payload_rechecked(self):
  ops=list(self.c.files.items());ops[0]=(ops[0][0],b'changed')
  with self.assertRaises(h.Refused):self.adapter.create_once(h.REPO,h.PARENT,ops,h.COMMIT_TITLE)
  self.assertEqual(len(self.hub.calls),0)
 def test_disallowed_endpoint(self):
  with self.assertRaises(h.Refused):h.HubCommitAdapter(SimpleNamespace(endpoint='https://wrong.invalid'),FakeAdd)
 def test_reconcile_wrong_receipt(self):
  self.receipt.write_text('{}')
  with self.assertRaises((h.Refused,KeyError)):h.reconcile_readonly(self.c,self.hub.get,self.receipt)
  self.assertEqual(len(self.hub.calls),0)
 def test_receipt_exists_before_api_call(self):
  original=self.hub.create_commit
  def inspect_receipt(**kw):
   self.assertEqual(json.loads(self.receipt.read_bytes())['state'],'started_no_retry')
   return original(**kw)
  self.hub.create_commit=inspect_receipt
  self.assertEqual(self.submit()['state'],'verified')
 def test_interrupted_after_receipt_never_resubmits(self):
  h.create_receipt(self.receipt,self.c)
  with self.assertRaises(h.Refused):self.submit()
  self.assertEqual(len(self.hub.calls),0)
  self.assertFalse(h.reconcile_readonly(self.c,self.hub.get,self.receipt)['retry_allowed'])
 def test_cli_has_no_write_mode(self):
  import subprocess
  proc=subprocess.run(['python','-B',str(p.ROOT/'hf_publisher.py'),'publish'],capture_output=True)
  self.assertNotEqual(proc.returncode,0)
 def test_real_sdk_operation_objects_fake_client(self):
  try:
   from huggingface_hub import CommitOperationAdd, HfApi, __version__
  except ImportError:self.skipTest('optional isolated SDK not installed')
  import inspect
  self.assertEqual(__version__,'0.34.4')
  signature=inspect.signature(HfApi.create_commit)
  self.assertTrue({'operations','parent_commit','revision','create_pr','run_as_future','repo_type','num_threads'} <= set(signature.parameters))
  api=h.HubCommitAdapter(self.hub,CommitOperationAdd)
  result=h.submit_once(self.c,self.hub.get,api,self.receipt,approved_plan_sha=h.REVIEW_PLAN_SHA)
  self.assertEqual(result['state'],'verified')
  self.assertTrue(all(isinstance(o,CommitOperationAdd) for o in self.hub.calls[0]['operations']))
  self.assertEqual(len(self.hub.calls),1)
if __name__=='__main__':unittest.main(verbosity=2)
