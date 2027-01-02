#!/usr/bin/env python3
"""Local review candidate: guarded one-commit adapter and read-only reconciliation.

This module deliberately has NO production submission CLI and creates NO authenticated
client. Only a separate, specifically authorized host may inject a write client.
The command-line entry point below is read-only and cannot submit.
"""
from __future__ import annotations
import argparse, dataclasses, hashlib, json, os, re, urllib.request
from pathlib import Path
from types import MappingProxyType
from typing import Callable, Mapping
import prepare as p
import readiness as r

REPO=p.REPO
PARENT=p.PARENT
REVIEW_PLAN_SHA='f38414c90ccef856be57dd6d1d5067f3224091858a60c71ce75eaa50792e8149'
REVIEW_INVENTORY_SHA='985a3152e21f1cc00b4adbe4bbf9cef25befe52b69d543b77db39aa6fd5f1794'
COMMIT_TITLE='Recover Causari #16 | reviewed plan '+REVIEW_PLAN_SHA
REV=re.compile(r'[0-9a-f]{40}')
MAX_BYTES=64*1024*1024
BASE='https://huggingface.co/api/datasets/'+REPO
RESOLVE='https://huggingface.co/datasets/'+REPO+'/resolve/'
class Refused(ValueError): pass
class ReconciliationRequired(RuntimeError): pass

def req(condition,message):
 if not condition: raise Refused(message)
def enc(x): return p.enc(x)
def sha(x): return p.sha(x)
def exact_revision(x): return isinstance(x,str) and REV.fullmatch(x) is not None

@dataclasses.dataclass(frozen=True)
class Candidate:
 plan_bytes: bytes
 inventory_bytes: bytes
 files: Mapping[str,bytes]
 @property
 def plan(self): return json.loads(self.plan_bytes)
 @property
 def inventory(self): return json.loads(self.inventory_bytes)

def validate_candidate(c:Candidate):
 req(sha(c.plan_bytes)==REVIEW_PLAN_SHA,'plan revision not the reviewed candidate')
 req(sha(c.inventory_bytes)==REVIEW_INVENTORY_SHA,'parent inventory revision not the reviewed candidate')
 plan=c.plan; inv=c.inventory
 req(plan['repo']==REPO and plan['parent']==PARENT and plan['write_allowed'] is False and plan['published'] is False and plan['deletions']==[], 'wrong plan scope')
 req(len(inv)==858 and sum(k.startswith('raw/') for k in inv)==852,'unexpected parent inventory')
 ops={op['path']:op for op in plan['operations']}
 req(len(ops)==len(plan['operations'])==69 and set(ops)==set(c.files),'unexpected operation roster')
 req(all(not (path.startswith('raw/') and path in inv) for path in ops),'historic raw write refused')
 for path,op in ops.items():
  b=c.files[path];req(type(b) is bytes and len(b)==op['size'] and sha(b)==op['sha256'],'candidate bytes do not match review')
  req((path in inv and op['kind']=='replace_projection' and op.get('old')==inv[path]) or (path not in inv and op['kind']=='add'),'wrong operation class')
 req(sum(op['kind']=='add' for op in ops.values())==63,'unexpected add count')
 return ops,inv

def load_reviewed(dest=p.ROOT/'candidate'):
 """Rebuild from the previously frozen sources, then check every staged byte."""
 plan,expected,inv=p.make()
 plan_bytes=(dest/'plan.json').read_bytes();inventory_bytes=(dest/'parent-inventory.json').read_bytes()
 req(plan_bytes==enc(plan) and inventory_bytes==enc(inv),'local plan differs from independent rebuild')
 root=dest/'files';req(root.is_dir() and not root.is_symlink(),'staging root unavailable')
 found={str(x.relative_to(root)) for x in root.rglob('*') if x.is_file() or x.is_symlink()}
 req(found==set(expected),'extra or missing staged file')
 for path,data in expected.items():
  f=root/path;req(not f.is_symlink() and f.read_bytes()==data,'staged file differs from frozen bytes')
 c=Candidate(plan_bytes,inventory_bytes,MappingProxyType(expected));validate_candidate(c);return c

def public_get(url,limit=MAX_BYTES):
 """Credential-free GET only; never used to publish."""
 req(url.startswith(BASE+'/') or url==BASE or url.startswith(RESOLVE) or url.startswith(r.SITE) or url=='https://api.github.com/repos/croviatrust/causari/pulls/117','unexpected public URL')
 with urllib.request.urlopen(urllib.request.Request(url,method='GET',headers={'User-Agent':'Mozilla/5.0'}),timeout=60) as response:
  b=response.read(limit+1)
 req(len(b)<=limit,'public read size limit')
 return b

def normalize_inventory(tree,siblings):
 """Read a complete pinned inventory; incomplete pages fail closed."""
 files={}
 for x in tree:
  if x['type']!='file':continue
  path=x['path']
  req(path not in files and type(x['size']) is int and x['size']>=0 and exact_revision(x['oid']),'invalid inventory entry')
  req(not path.startswith('/') and '\\' not in path and all(z not in ('','.','..') for z in path.split('/')),'invalid inventory path')
  value={'oid':x['oid'],'size':x['size']}
  if 'lfs' in x:
   l=x['lfs'];req(isinstance(l,dict) and re.fullmatch('[0-9a-f]{64}',l['oid']) and l['size']==x['size'] and type(l['pointerSize']) is int,'invalid LFS identity')
   value['lfs']=l
  if 'xetHash' in x:value['xetHash']=x['xetHash']
  files[path]=value
 paths=[x['rfilename'] for x in siblings]
 req(len(paths)==len(set(paths)) and set(paths)==set(files),'inventory is incomplete or inconsistent')
 return files

def head(get):
 rev=json.loads(get(BASE))['sha'];req(exact_revision(rev),'invalid remote HEAD');return rev
def inventory(get,rev):
 req(exact_revision(rev),'untrusted revision')
 tree=json.loads(get(BASE+'/tree/'+rev+'?recursive=true&expand=false'))
 record=json.loads(get(BASE+'/revision/'+rev))
 req(record['sha']==rev,'revision mismatch')
 return normalize_inventory(tree,record['siblings'])

def preflight(c,get):
 validate_candidate(c)
 result=r.checks(c.plan,get)
 req(result['ready_for_separate_review'] is True and result['write_allowed'] is False
     and all(v is True for v in result['public_checks'].values()),'public preflight not confirmed')
 remote=inventory(get,PARENT)
 req(remote==c.inventory,'remote parent inventory differs from review')
 req(head(get)==PARENT,'remote main moved during preflight')
 return {'status':'preflight_verified','checks':result['public_checks'],'parent':PARENT,'operations':69,'historic_raw':852}

class HubCommitAdapter:
 """Real SDK interface, but no authentication or client construction here.

 Caller must obtain separate user approval and supply an appropriately scoped,
 authenticated HfApi. The local test suite injects a fake API, optionally with
 real CommitOperationAdd instances from huggingface_hub==0.34.4.
 """
 def __init__(self,api,add_factory):
  req(getattr(api,'endpoint',None)=='https://huggingface.co','unexpected SDK endpoint')
  self._api=api;self._add_factory=add_factory
 def create_once(self,repo,parent,operations,message):
  req(repo==REPO and parent==PARENT and message==COMMIT_TITLE,'unexpected submit target')
  req(len(operations)==69 and len({path for path,b in operations})==69,'unexpected operation count')
  # Validate even here, independently of the caller: exact plan path, hash,
  # and size; operations are bytes, not mutable paths.
  raw_plan=(p.ROOT/'candidate/plan.json').read_bytes()
  req(sha(raw_plan)==REVIEW_PLAN_SHA,'review plan missing or changed')
  approved={op['path']:op for op in json.loads(raw_plan)['operations']}
  req(set(approved)=={path for path,b in operations},'operation paths not reviewed')
  for path,b in operations:
   op=approved[path];req(type(b) is bytes and len(b)==op['size'] and sha(b)==op['sha256'],'operation bytes not reviewed')
   req(not(path.startswith('raw/') and op['kind']!='add'),'historic raw write refused')
  additions=[self._add_factory(path_in_repo=path,path_or_fileobj=b) for path,b in operations]
  # One logical API call. SDK may perform upload/pre-upload transport work.
  # parent_commit precondition protects the branch even if a transport retries.
  result=self._api.create_commit(repo_id=repo,repo_type='dataset',revision='main',parent_commit=parent,create_pr=False,run_as_future=False,commit_message=message,operations=additions,num_threads=1)
  oid=getattr(result,'oid',None)
  req(exact_revision(oid) and oid!=parent,'commit response not conclusive')
  return oid

def verify_revision(c,get,rev):
 ops,old=validate_candidate(c);req(exact_revision(rev) and rev!=PARENT,'unconfirmed revision')
 req(head(get)==rev,'main is not the returned revision')
 history=json.loads(get(BASE+'/commits/'+rev))
 req(isinstance(history,list) and len(history)>=2 and history[0]['id']==rev
     and history[0]['title']==COMMIT_TITLE and history[1]['id']==PARENT,
     'public commit history does not match expected transition')
 new=inventory(get,rev)
 req(set(new)==set(old)|set(ops) and len(new)==921,'extra or missing paths in committed inventory')
 for path in set(old)-set(ops):req(new[path]==old[path],'historical or unrelated inventory identity changed')
 for path,op in ops.items():
  v=new[path];data=c.files[path]
  req(v['size']==op['size'],'committed size differs')
  if 'lfs' in v:req(v['lfs']['oid']==op['sha256'],'LFS digest differs')
  else:req(v['oid']==p.gitblob(data),'Git blob digest differs')
  if path in c.plan['lfs_new_paths']:req('lfs' in v,'expected LFS object missing')
  blob=get(RESOLVE+rev+'/'+path)
  req(isinstance(blob,bytes) and len(blob)==op['size'] and sha(blob)==op['sha256'],'committed content does not match plan')
 req(head(get)==rev,'main moved during verification')
 return {'state':'verified','revision':rev,'checked_changed_files':69,'preserved_historical_raw':852,'preserved_other_unchanged':0,'total_files':921,'deletions':0}
# All receipt paths are LOCAL. An existing receipt is never overwritten by a
# fresh submission and cannot be reset via this module.
def create_receipt(path,c):
 path=Path(path);req(not path.exists(),'prior attempt receipt exists: reconcile only')
 data={'schema':'causari.hf16.attempt.v1','plan_sha256':sha(c.plan_bytes),'target':REPO,'parent':PARENT,'commit_title':COMMIT_TITLE,'state':'started_no_retry','response_revision':None}
 # exclusive creates stop concurrent local attempts; fsync before the call
 with path.open('xb') as f:f.write(enc(data));f.flush();os.fsync(f.fileno())
 syncdir(path.parent)
 return data
def syncdir(path):
 fd=os.open(path,os.O_RDONLY)
 try:os.fsync(fd)
 finally:os.close(fd)
def update_receipt(path,record):
 path=Path(path);tmp=path.with_name(path.name+'.next')
 with tmp.open('xb') as f:f.write(enc(record));f.flush();os.fsync(f.fileno())
 os.replace(tmp,path);syncdir(path.parent)

def submit_once(c,get,adapter,receipt_path,*,approved_plan_sha):
 """Future host callable only. No CLI exposes this function.

 approved_plan_sha is a binding to a separately user-approved plan, not an
 authorization primitive. The host must enforce user approval independently.
 After any ambiguous outcome, do not call create_commit again.
 """
 req(approved_plan_sha==REVIEW_PLAN_SHA,'specific plan approval absent')
 path=Path(receipt_path);req(not path.exists(),'prior attempt exists: reconcile only')
 preflight(c,get)
 data=create_receipt(path,c)
 operations=tuple((op['path'],c.files[op['path']]) for op in c.plan['operations'])
 try:
  oid=adapter.create_once(REPO,PARENT,operations,COMMIT_TITLE)
  req(exact_revision(oid) and oid!=PARENT,'unconfirmed commit response')
 except Exception as exc:
  # No error body/token/URLs are recorded. The attempt remains a hard stop.
  data.update(state='ambiguous_or_rejected_no_retry',error_type=type(exc).__name__)
  update_receipt(path,data)
  raise ReconciliationRequired('submission not confirmed: reconcile read-only; never retry automatically') from None
 data.update(state='response_received',response_revision=oid);update_receipt(path,data)
 try:result=verify_revision(c,get,oid)
 except Exception as exc:
  data.update(state='verification_incomplete_no_retry',error_type=type(exc).__name__);update_receipt(path,data)
  raise ReconciliationRequired('response received but verification incomplete; reconcile read-only') from None
 data.update(state='verified',result=result);update_receipt(path,data)
 return result

def reconcile_readonly(c,get,receipt_path):
 """Reconcile a lost response without creating a commit, even if HEAD unchanged."""
 validate_candidate(c)
 data=json.loads(Path(receipt_path).read_bytes())
 req(data['schema']=='causari.hf16.attempt.v1' and data['plan_sha256']==REVIEW_PLAN_SHA and data['target']==REPO and data['parent']==PARENT and data['commit_title']==COMMIT_TITLE,'receipt not bound to this plan')
 rev=head(get)
 if rev==PARENT:return {'state':'not_confirmed_head_unchanged','write_allowed':False,'retry_allowed':False}
 known=data.get('response_revision')
 req(not known or known==rev,'HEAD differs from recorded response; human review required')
 result=verify_revision(c,get,rev)
 return {**result,'state':'reconciled_verified_state','write_allowed':False,'retry_allowed':False}

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=['review','preflight','reconcile']);ap.add_argument('--receipt',type=Path);args=ap.parse_args()
 c=load_reviewed()
 if args.mode=='review':result={'state':'local_review_only','plan_sha256':REVIEW_PLAN_SHA,'operations':len(c.files),'historic_raw':852,'write_allowed':False}
 elif args.mode=='preflight':result={**preflight(c,public_get),'write_allowed':False}
 else:
  if args.receipt is None:ap.error('--receipt required for read-only reconciliation')
  result=reconcile_readonly(c,public_get,args.receipt)
 print(json.dumps(result,indent=2))
