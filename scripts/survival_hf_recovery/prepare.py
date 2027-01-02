#!/usr/bin/env python3
"""Offline, non-publishing candidate for one append-only HF recovery.

No credentials, upload, deletion, account mutation or network use.
"""
from pathlib import Path
import argparse, hashlib, json, re, sys, os
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'source/base/scripts'))
import survival_dataset as builder

PARENT='cf3380641a3fce67fe8ab6a361edc7794d911dc0'
GITHUB16='97f5eda4701eb8f37e50a7026be552ff547a691e'
GITHUB15='d28d93d111e7a03e6e57ae7f142501042131d629'
REPO='CroviaResearch/causari-survival'
NEW='2026/16'
HIST='2026/15'
TABLES={'reports':'data/reports.jsonl','repositories':'data/repositories.jsonl','agents':'data/agents.jsonl'}
SIDE='metadata/doi-revisions.json'
META=set(TABLES.values())|{'README.md','manifest.json','.gitattributes'}
REPORT_HASHES={
 'report15-original':'15af6ee34107a43c52e69356851b19408ce6660ac0c3d506fd40224ccd20c1c2',
 'report15-canonical':'c3cad11972ba7f2198a110b5f8453bf5b1c87b7b507be5f039023ca10a1e22f2',
 'report16-original':'a6bf6ba0f361231aac727cc247871fe326b546cabedfe72d6f2e66e24fb821c7',
 'report16-canonical':'e508edd6b31b5ed9a4bf0a6d532230dfe47885ea549b591bd7a87cb7007ad42c'}
MANIFEST16='8ddddc77fb83681062edadaa5aabc375fda82ce593d1ec74cba6d3fa6f105f76'
def require(ok,msg):
 if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def gitblob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
def jlines(rows):return b''.join((builder._dump(x)+'\n').encode() for x in rows)
def parse_lines(b):
 require(b.endswith(b'\n') and all(x.strip() for x in b.splitlines()),'malformed JSONL')
 return [json.loads(x) for x in b.splitlines()]
def inventory(tree,siblings):
 files={}
 for x in tree:
  if x['type']!='file':continue
  p=x['path']
  require(p not in files and type(x['size']) is int and x['size']>=0 and re.fullmatch('[0-9a-f]{40}',x['oid']),f'invalid entry {p}')
  require(p in META|{'.gitattributes'} or re.fullmatch(r'raw/2026/\d\d/(report\.json|repos/[A-Za-z0-9_.-]+\.json)',p),f'unexpected parent path {p}')
  v={'oid':x['oid'],'size':x['size']}
  if 'lfs' in x:
   l=x['lfs'];require(re.fullmatch('[0-9a-f]{64}',l['oid']) and l['size']==x['size'] and type(l['pointerSize']) is int,'invalid LFS identity');v['lfs']=l
  if 'xetHash'in x:v['xetHash']=x['xetHash']
  files[p]=v
 s=[i['rfilename'] for i in siblings]
 require(len(s)==len(set(s)) and set(s)==set(files),'inventory disagreement')
 require(len(files)==858 and sum(p.startswith('raw/') for p in files)==852,'unexpected parent inventory')
 return files
def pinned(base,files,p):
 require(p in files,f'missing pinned {p}')
 b=(base/p).read_bytes();x=files[p]
 require(len(b)==x['size'] and (sha(b)==x['lfs']['oid'] if 'lfs' in x else gitblob(b)==x['oid']),f'pinned identity mismatch: {p}')
 return b
def report(b,ident):
 d=json.loads(b);require(d['id']==ident and d['number']==int(ident.split('/')[1]),'report identity mismatch');return d
def audit_paths(r):
 rows=[(True,x) for x in r.get('repositories',[])]+[(False,x) for x in r.get('not_aggregated',[])]
 paths=[x['audit_file'] for _,x in rows]
 require(len(paths)==len(set(paths)) and all(re.fullmatch(r'repos/[A-Za-z0-9_.-]+\.json',x) for x in paths),'bad audit inventory')
 require(len({x['repo'].lower() for _,x in rows})==len(rows),'duplicate repository')
 return rows
def projection_only(old,new,ident,doi,concept):
 a=report(old,ident);b=report(new,ident)
 fields={'doi','concept_doi','zenodo'}
 require({k:v for k,v in a.items() if k not in fields}=={k:v for k,v in b.items() if k not in fields},'measurement or provenance changed')
 require(a.get('doi') is None and a.get('concept_doi') is None and b['doi']==doi and b['concept_doi']==concept,'inconsistent DOI transition')
 require(b['zenodo']['record_id']==int(doi.rsplit('.',1)[1]) and b['zenodo']['version']=='#'+str(b['number']),'inconsistent deposit identity')
 return b
def rowkeys(kind, rows):
 if kind=='reports':return [r['id'] for r in rows]
 return [(r['report_id'],r['repo' if kind=='repositories' else 'agent']) for r in rows]
def check_tables(tables,reports,counts):
 expected={'reports':[r['id'] for r in reports],'repositories':[(r['id'],x['repo']) for r in reports for _,x in audit_paths(r)],'agents':[(r['id'],a) for r in reports for a in r.get('by_agent',{})]}
 for k,raw in tables.items():
  values=parse_lines(raw);keys=rowkeys(k,values);exp=expected[k]
  require(len(keys)==len(set(keys)) and set(keys)==set(exp) and len(keys)==counts[k],f'{k}: unexpected row identity/count')
  ids=[x if k=='reports' else x[0] for x in keys]
  require(ids==sorted(ids),'out-of-order report rows')
  for row in values:
   rid=row['id'] if k=='reports' else row['report_id']
   require(row['number' if k=='reports' else 'report_number']==int(rid.split('/')[1]),'row number mismatch')
   if k=='reports':require(row['raw_report_json']==f'raw/{rid}/report.json','raw report pointer mismatch')
   if k=='repositories':require(row['raw_audit_json']==f'raw/{rid}/'+next(x['audit_file'] for r in reports if r['id']==rid for _,x in audit_paths(r) if x['repo']==row['repo']),'raw audit pointer mismatch')
def readme(old,r15,r16):
 s=old.decode()
 replacements={
 'Reports included': '- Reports included: 16 (#1 to #16, 2026-09-20 to '+r16['date']+')',
 'Repositories in the latest report':f'- Repositories in the latest report: {len(audit_paths(r16))} ({len(r16["repositories"])} aggregated, {len(r16["not_aggregated"])} measured but below the sample floor)',
 'Latest report':f'- Latest report: [Survival Report #16](https://causari.dev/reports/survival/{NEW}/) · DOI [{r16["doi"]}](https://doi.org/{r16["doi"]})'}
 for label,new in replacements.items():
  s,n=re.subn(r'^- '+re.escape(label)+r':[^\r\n]*$',lambda _:new,s,flags=re.M);require(n==1,f'README {label}')
 oldnote='The `raw/` tree is byte-identical to the published site. The `data/` tables are derived from it; if they ever disagree, the raw bytes are the record.'
 newnote='The `raw/` tree preserves the bytes captured at dataset ingestion; later DOI-only revisions of the website do not rewrite historical raw data or table rows. The `data/` tables are derived from the captured reports. See [DOI metadata revisions](metadata/doi-revisions.json) for the later registration of #15 and the distinction between the #16 archived and DOI-enriched report bytes. If measurement values disagree, the captured raw bytes are the record.'
 require(s.count(oldnote)==1,'README raw note drift');s=s.replace(oldnote,newnote)
 oldcite='Where available, the Zenodo DOI is recorded in `doi` in `data/reports.jsonl`; a null DOI means no deposit is recorded in the source report. Cite the dated report URL and its method version, and include the DOI where present.'
 newcite=f'Where available, the Zenodo DOI is recorded in `doi` in `data/reports.jsonl`; a null DOI means it was not recorded at ingestion, not that no deposit exists today. For #15 use [{r15["doi"]}](https://doi.org/{r15["doi"]}), a historical deposit with its own concept linked to the series; the original row stays unchanged. Consult `metadata/doi-revisions.json` for current publication metadata. Cite the dated report URL and its method version, and include the DOI where present.'
 require(s.count(oldcite)==1,'README cite note drift');return s.replace(oldcite,newcite).encode()
def make(base=ROOT/'baseline',inp=ROOT/'input'):
 tree_b=(base/'hf-tree.json').read_bytes();sib_b=(base/'hf-siblings.json').read_bytes()
 files=inventory(json.loads(tree_b),json.loads(sib_b))
 oldmanifest=json.loads(pinned(base,files,'manifest.json'))
 require(oldmanifest['schema']==builder.SCHEMA and oldmanifest['reports']==[f'2026/{i:02}' for i in range(1,16)] and oldmanifest['latest']==HIST and oldmanifest['rows']=={'reports':15,'repositories':836,'agents':223},'unexpected parent manifest')
 raw_reports=[pinned(base,files,f'raw/{i}/report.json') for i in oldmanifest['reports']]
 reports=[report(b,i) for b,i in zip(raw_reports,oldmanifest['reports'])]
 referenced={f'raw/{r["id"]}/report.json' for r in reports}|{f'raw/{r["id"]}/{x["audit_file"]}' for r in reports for _,x in audit_paths(r)}
 historical={p for p in files if p.startswith('raw/')}
 require(referenced<=historical,'historical audit reference missing')
 extras=sorted(historical-referenced)
 require(extras==['raw/2026/02/repos/All-Hands-AI__OpenHands.json'],'unexpected unreferenced historical inventory')
 oldtables={k:pinned(base,files,p) for k,p in TABLES.items()};check_tables(oldtables,reports,oldmanifest['rows'])
 old15=(inp/'report15-zenodo.json').read_bytes();new15=(inp/'report15-canonical.json').read_bytes();old16=(inp/'zenodo16/report.json').read_bytes();new16=(inp/'report16-canonical.json').read_bytes()
 for k,b in zip(REPORT_HASHES,[old15,new15,old16,new16]):require(sha(b)==REPORT_HASHES[k],f'changed report {k}')
 require(old15==raw_reports[-1],'HF #15 differs from original deposited bytes')
 r15=projection_only(old15,new15,HIST,'10.5281/zenodo.25877624','10.5281/zenodo.25877623')
 r16=projection_only(old16,new16,NEW,'10.5281/zenodo.25726374','10.5281/zenodo.22863965')
 require(r15['zenodo']['historical_backfill'] is True and r15['zenodo']['series_concept_doi']==r16['concept_doi'],'wrong series relationship')
 require(not any(p.startswith('raw/'+NEW+'/') for p in files),'#16 already present')
 m=(inp/'zenodo16/MANIFEST.json').read_bytes();require(sha(m)==MANIFEST16,'deposit manifest drift')
 manifest_files=json.loads(m)['files'];mf={x['path']:x for x in manifest_files};require(len(mf)==len(manifest_files),'duplicate deposit manifest path')
 require(mf['report.json']['sha256']==sha(old16),'archive report not in deposit manifest')
 audits=audit_paths(r16); require(len(audits)==61,'unexpected audit count')
 require({x['audit_file'] for _,x in audits}=={x for x in mf if x.startswith('repos/')},'deposit audit roster mismatch')
 add={f'raw/{NEW}/report.json':new16};newrows=[]
 attrs=pinned(base,files,'.gitattributes');require(attrs.endswith(b'\n'),'attributes newline')
 extra=[]
 for included,row in audits:
  path=row['audit_file'];b=(inp/'zenodo16'/path).read_bytes();x=mf[path]
  require(len(b)==x['bytes'] and sha(b)==x['sha256'],f'archive audit mismatch {path}')
  a=json.loads(b);require(a['total_commits']==row['total_commits'],'audit commits differ')
  for k in ('verified','probable'):
   require(all(a.get(k,{}).get(n)==v for n,v in (row.get(k) or {}).items()),f'{k} audit mismatch {path}')
  norm=lambda u:u.removesuffix('/').removesuffix('.git').lower()
  require(norm(a['repository']['origin'])==norm(row['url']),'audit repository mismatch')
  p=f'raw/{NEW}/{path}';require(p not in files and p not in add,'raw overwrite')
  add[p]=b;newrows.append(builder.repository_row(r16,row,included,p))
  if len(b)>10*1024*1024:extra.append(p)
 newrows.sort(key=lambda r:r['repo'].lower())
 more={'reports':[builder.report_row(r16)],'repositories':newrows,'agents':builder.agent_rows(r16)}
 nexttables={k:oldtables[k]+jlines(more[k]) for k in TABLES}
 nextmanifest={**oldmanifest,'latest':NEW,'reports':oldmanifest['reports']+[NEW],'rows':{k:len(parse_lines(v)) for k,v in nexttables.items()}}
 check_tables(nexttables,reports+[r16],nextmanifest['rows'])
 for k,p in TABLES.items():require(nexttables[k].startswith(oldtables[k]),'history row rewrite');add[p]=nexttables[k]
 add['manifest.json']=enc(nextmanifest)
 add['README.md']=readme(pinned(base,files,'README.md'),r15,r16)
 if extra:add['.gitattributes']=attrs+b''.join((p+' filter=lfs diff=lfs merge=lfs -text\n').encode() for p in sorted(extra))
 add[SIDE]=enc({'schema':'causari.doi_metadata_revisions.v1','scope':'DOI-only metadata; original historical rows and measurements are unchanged','historical_backfill':{'report_id':HIST,'raw_path':f'raw/{HIST}/report.json','raw_sha256':sha(old15),'canonical_report_sha256':sha(new15),'canonical_source':f'https://causari.dev/reports/survival/{HIST}/report.json','doi':r15['doi'],'concept_doi':r15['concept_doi'],'zenodo':r15['zenodo'],'relation':'IsPartOf','dataset_table_doi_at_ingestion':None},'report16':{'report_id':NEW,'raw_path':f'raw/{NEW}/report.json','raw_sha256':sha(new16),'original_zenodo_report_sha256':sha(old16),'canonical_source':f'https://causari.dev/reports/survival/{NEW}/report.json','doi':r16['doi'],'concept_doi':r16['concept_doi'],'zenodo':r16['zenodo']}})
 operations=[{'path':p,'kind':'replace_projection' if p in files else 'add','size':len(b),'sha256':sha(b),**({'old':files[p]} if p in files else {})} for p,b in sorted(add.items())]
 plan={'schema':'causari.hf16.local_plan.v1','status':'local_review_only','published':False,'write_allowed':False,'repo':REPO,'parent':PARENT,'source_current_report16_commit':GITHUB16,'historical_report15_review_commit':GITHUB15,'requires_before_any_future_publication':['Explicit separate user authorization','HF main equals parent','Complete pinned parent inventory equals this captured inventory','Report #15 DOI alignment merged and live canonical bytes match expected digest','Report #16 dated and latest site canonical bytes match expected digest','Use one additive commit with exact parent precondition; no delete operations; confirm committed revision and unchanged historic inventory; stop on ambiguous response'],'expected_source_sha256':{'15':sha(new15),'16':sha(new16)},'parent_inventory_sha256':sha(enc(files)),'parent_tree_capture_sha256':sha(tree_b),'parent_siblings_capture_sha256':sha(sib_b),'old_latest':HIST,'new_latest':NEW,'hist_raw_paths':852,'historical_raw_paths_referenced':851,'historical_unreferenced_paths_preserved':extras,'historical_raw_content_downloaded':15,'historical_raw_protection':'All 852 paths pinned by immutable Git/LFS identity; 15 small report bytes downloaded and checked, other historical audit bytes not redownloaded','hist_rows':oldmanifest['rows'],'rows_after':nextmanifest['rows'],'operations':operations,'deletions':[],'lfs_new_paths':sorted(extra)}
 validate_plan(plan,add,files,oldtables,attrs)
 return plan,add,files
def validate_plan(plan,add,files,oldtables,attrs):
 require(plan['repo']==REPO and plan['parent']==PARENT and plan['status']=='local_review_only' and plan['published'] is False and plan['write_allowed'] is False and plan['deletions']==[],'not local-only or wrong parent')
 require(plan['parent_inventory_sha256']==sha(enc(files)),'parent inventory changed')
 seen=set(); raw=set()
 for op in plan['operations']:
  p=op['path'];require(p not in seen,'duplicate op');seen.add(p)
  israw=bool(re.fullmatch(r'raw/2026/16/(report\.json|repos/[A-Za-z0-9_.-]+\.json)',p))
  require(p in META or p==SIDE or israw,'unexpected op path')
  if israw:
   require(p not in files and op['kind']=='add','raw overwrite refused');raw.add(p)
  elif p==SIDE:require(p not in files and op['kind']=='add','sidecar overwrite refused')
  else:require(p in files and op['kind']=='replace_projection' and op['old']==files[p],'projection old identity mismatch')
  b=add.get(p);require(isinstance(b,bytes) and len(b)==op['size'] and sha(b)==op['sha256'],'staged digest mismatch')
 require(seen==set(add) and len(raw)==62 and set(TABLES.values())|{'README.md','manifest.json',SIDE}<=seen,'incomplete candidate')
 for k,p in TABLES.items():require(add[p].startswith(oldtables[k]),f'old table rewritten: {k}')
 if '.gitattributes' in add:
  require(add['.gitattributes'].startswith(attrs),'LFS rules rewritten')
  require(add['.gitattributes'][len(attrs):]==b''.join((p+' filter=lfs diff=lfs merge=lfs -text\n').encode() for p in plan['lfs_new_paths']),'unexpected LFS rule')
  require(set(plan['lfs_new_paths'])=={p for p in raw if len(add[p])>10*1024*1024},'LFS threshold mismatch')
 require(sha(add[f'raw/{NEW}/report.json'])==REPORT_HASHES['report16-canonical'],'new raw report changed')
 require(json.loads(add['manifest.json'])['reports']==[f'2026/{i:02}' for i in range(1,17)],'manifest history changed')
 return True
def stage(dest):
 require(not dest.exists(),'destination must be absent')
 plan,files,inventory=make()
 dest.mkdir()
 for p,b in files.items():
  f=dest/'files'/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
 (dest/'plan.json').write_bytes(enc(plan))
 (dest/'parent-inventory.json').write_bytes(enc(inventory))
 return plan
def check(dest):
 plan,files,inv=make()
 require((dest/'plan.json').read_bytes()==enc(plan),'plan changed')
 require((dest/'parent-inventory.json').read_bytes()==enc(inv),'inventory changed')
 actual={str(x.relative_to(dest/'files')) for x in (dest/'files').rglob('*') if x.is_file() or x.is_symlink()}
 require(actual==set(files),'staged paths changed')
 for p,b in files.items():
  f=dest/'files'/p;require(not f.is_symlink() and f.read_bytes()==b,f'staged bytes changed: {p}')
 return plan
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=['stage','check']);ap.add_argument('dir',type=Path);args=ap.parse_args()
 result=(stage if args.mode=='stage' else check)(args.dir)
 print(json.dumps({k:result[k] for k in ('status','write_allowed','hist_raw_paths','hist_rows','rows_after','lfs_new_paths')},indent=2));print('operations',len(result['operations']),'deletions',len(result['deletions']))
