#!/usr/bin/env python3
"""Read-only public checks, even when every check passes publication is forbidden."""
import urllib.request,json,re
from pathlib import Path
import prepare as p
BASE='https://huggingface.co/api/datasets/'+p.REPO
SITE='https://causari.dev/reports/survival/'
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,method='GET',headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r: return r.read()
def checks(plan,fetch=get):
 checks={}
 try:checks['hf_parent_matches']=json.loads(fetch(BASE))['sha']==p.PARENT
 except Exception:checks['hf_parent_matches']=None
 try:
  tree=json.loads(fetch(BASE+'/tree/'+p.PARENT+'?recursive=true&expand=false'))
  rev=json.loads(fetch(BASE+'/revision/'+p.PARENT))
  inv=p.inventory(tree,rev['siblings'])
  checks['complete_parent_inventory_matches']=rev['sha']==p.PARENT and p.sha(p.enc(inv))==plan['parent_inventory_sha256']
 except Exception:checks['complete_parent_inventory_matches']=None
 for k,url,expected in [('report15_live_matches',SITE+'2026/15/report.json',plan['expected_source_sha256']['15']),('report16_live_matches',SITE+'2026/16/report.json',plan['expected_source_sha256']['16']),('latest_report_matches',SITE+'latest.json',plan['expected_source_sha256']['16'])]:
  try:checks[k]=p.sha(fetch(url))==expected
  except Exception:checks[k]=None
 try:
  issue=json.loads(fetch('https://api.github.com/repos/croviatrust/causari/pulls/117'))
  checks['doi15_pr_merged']=issue['merged'] is True and issue['head']['sha']==p.GITHUB15
 except Exception:checks['doi15_pr_merged']=None
 try:checks['hf_parent_still_matches']=json.loads(fetch(BASE))['sha']==p.PARENT
 except Exception:checks['hf_parent_still_matches']=None
 return {'public_checks':checks,'ready_for_separate_review':all(x is True for x in checks.values()),'write_allowed':False,'publication_attempted':False}
if __name__=='__main__':
 plan=json.loads((p.ROOT/'candidate/plan.json').read_bytes());print(json.dumps(checks(plan),indent=2))
