#!/usr/bin/env python3
"""Stage a single new public Survival Report without rewriting history.

Default CLI is read-only: prepare an exact, reviewable commit plan. It never
uses credentials, never touches the legacy sync workflow, and cannot publish.
`submit` is deliberately a separate callable for a future, explicitly approved
publisher; it is exercised only with a simulated client in this candidate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request

import survival_dataset as builder
import survival_dataset_weekly_preview as preview

TABLES = {'reports': 'data/reports.jsonl', 'repositories': 'data/repositories.jsonl', 'agents': 'data/agents.jsonl'}
META = {'README.md', 'manifest.json', '.gitattributes', *TABLES.values()}
MAX_FILE = 64 * 1024 * 1024
MAX_TOTAL = 2 * 1024 * 1024 * 1024
SHA = re.compile(r'[0-9a-f]{40}')
SCHEMA = 'causari.survival_append_plan.v1'
require = preview.require


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, method='GET'), timeout=45) as r:
        data = r.read(MAX_FILE + 1)
    require(len(data) <= MAX_FILE, 'file exceeds safe size limit')
    return data


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + '\n').encode()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def rows(data):
    require(not data or data.endswith(b'\n'), 'JSONL missing final newline')
    require(all(line.strip() for line in data.splitlines()), 'blank JSONL line')
    return [json.loads(line) for line in data.splitlines()]


def row_bytes(values):
    return b''.join((builder._dump(v)+'\n').encode() for v in values)


def checked_report(data, ident):
    value = json.loads(data)
    require(value['id'] == ident and type(value['number']) is int and value['number'] == preview.key(ident)[1], 'report identity mismatch')
    preview.audit_refs(value)
    return value


def expected_keys(reports):
    result = {'reports': [], 'repositories': [], 'agents': []}
    for r in reports:
        rid = r['id']
        result['reports'].append(rid)
        result['repositories'].extend((rid, x['repo']) for x in (r.get('repositories') or [])+(r.get('not_aggregated') or []))
        result['agents'].extend((rid, x) for x in (r.get('by_agent') or {}))
    return result


def row_key(kind, row):
    if kind == 'reports':
        require(row['number'] == preview.key(row['id'])[1], 'report table number mismatch')
        return row['id']
    rid = row['report_id']
    require(row['report_number'] == preview.key(rid)[1], 'table report number mismatch')
    return rid, row['repo' if kind == 'repositories' else 'agent']


def verify_tables(tables, reports, manifest):
    expected = expected_keys(reports)
    for k,data in tables.items():
        actual = [row_key(k,r) for r in rows(data)]
        require(len(expected[k]) == len(set(expected[k])), f'duplicate report keys in {k}')
        require(len(actual) == len(set(actual)) and set(actual) == set(expected[k]), f'identity mismatch in {k}')
        require(len(actual) == manifest['rows'][k], f'count mismatch in {k}')
        require([preview.key(x if k == 'reports' else x[0]) for x in actual] == sorted(preview.key(x if k == 'reports' else x[0]) for x in actual), f'out-of-order {k}')


def readme_update(original, reports):
    first,last = reports[0],reports[-1]
    count=len(last.get('repositories') or [])
    other=len(last.get('not_aggregated') or [])
    doi=last.get('doi')
    require(doi is None or isinstance(doi,str) and re.fullmatch(r'10\.[0-9]+/[A-Za-z0-9./_-]+',doi), 'invalid DOI')
    lines = {
        'Reports included': f'- Reports included: {len(reports)} (#{first["number"]} to #{last["number"]}, {first["date"]} to {last["date"]})',
        'Repositories in the latest report': f'- Repositories in the latest report: {count+other} ({count} aggregated, {other} measured but below the sample floor)',
        'Latest report': f'- Latest report: [Survival Report #{last["number"]}](https://causari.dev/reports/survival/{last["id"]}/)' + (f' · DOI [{doi}](https://doi.org/{doi})' if doi else ' · DOI pending deposit.'),
    }
    text=original.decode('utf-8')
    for label,replacement in lines.items():
        require('\n' not in replacement and '\r' not in replacement, 'invalid README summary')
        text,n=re.subn(r'^- '+re.escape(label)+r':[^\r\n]*$',lambda _:replacement,text,flags=re.M)
        require(n==1,f'expected exactly one README summary: {label}')
    return text.encode()


def stage(out: Path, get=fetch):
    require(not out.exists(), 'output already exists: use a new directory')
    parent=json.loads(get(preview.INFO))['sha']
    require(isinstance(parent,str) and SHA.fullmatch(parent), 'invalid parent commit')
    tree=json.loads(get(f'{preview.INFO}/revision/{parent}?blobs=true'))
    require(tree['sha']==parent,'inventory revision mismatch')
    files={}
    for i in tree['siblings']:
        p=i['rfilename']
        require(p not in files and i.get('blobId') and type(i.get('size')) is int and i['size']>=0, 'invalid inventory')
        files[p]=i
    def pinned(p):
        require(p in files,f'missing {p}')
        data=get(f'{preview.RESOLVE}/{parent}/{p}')
        require(preview.ident(data,files[p]),f'pinned digest mismatch: {p}')
        return data
    manifest=json.loads(pinned('manifest.json'))
    require(manifest['schema']==builder.SCHEMA,'unknown schema')
    ids=manifest['reports']
    require(isinstance(ids,list) and ids and [preview.key(x) for x in ids]==sorted(set(preview.key(x) for x in ids)), 'invalid report order')
    require(manifest['latest']==ids[-1], 'manifest latest mismatch')
    reports=[]
    for ident in ids:
        report=checked_report(pinned(f'raw/{ident}/report.json'),ident)
        require(all(f'raw/{ident}/{p}' in files for p in preview.audit_refs(report)),f'historical audit missing in {ident}')
        reports.append(report)
    tables={k:pinned(v) for k,v in TABLES.items()}
    verify_tables(tables,reports,manifest)
    old=pinned(f'raw/{ids[-1]}/report.json')
    require(get(f'{preview.SITE}/{ids[-1]}/report.json')==old,'latest historical report changed')
    latest=get(f'{preview.SITE}/latest.json')
    ident=json.loads(latest)['id']; new=checked_report(latest,ident)
    require(latest==get(f'{preview.SITE}/{ident}/report.json'),'latest and dated report disagree')
    def stable():
        require(json.loads(get(preview.INFO))['sha']==parent,'HF HEAD changed; review again')
        require(get(f'{preview.SITE}/latest.json')==latest,'source changed; review again')
    summary={'schema':SCHEMA,'repo':preview.REPO,'parent':parent,'old_latest':ids[-1],'source_latest':ident,'source_sha256':sha256(latest), 'historic_raw_paths':sum(p.startswith('raw/') for p in files),'historic_rows':manifest['rows'],'historic_raw_bytes_rechecked':False,'published':False,'operations':[]}
    if ident==ids[-1]:
        require(latest==old,'historical report changed')
        stable();summary['status']='in_sync';return summary
    require(new['number']==reports[-1]['number']+1 and preview.key(ident)>preview.key(ids[-1]),'non-consecutive report: manual recovery required')
    new_prefix=f'raw/{ident}/'
    require(not any(p.startswith(new_prefix) for p in files),'new report path already exists')
    require(manifest['rows']['reports']==len(ids),'report count mismatch')
    # Stage only new bytes; never copy/recalculate historic raw audit files.
    out.mkdir(parents=True)
    total=0
    def add(p,data):
        nonlocal total
        require(p in META or p.startswith(new_prefix),f'not allowed: {p}')
        require(not p.startswith('raw/') or p not in files,f'history collision: {p}')
        require(not any(x['path']==p for x in summary['operations']), f'duplicate operation: {p}')
        total+=len(data);require(total<=MAX_TOTAL,'candidate too large')
        dest=out/'files'/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        summary['operations'].append({'path':p,'sha256':sha256(data),'size':len(data)})
    add(new_prefix+'report.json',latest)
    attributes=pinned('.gitattributes')
    require(attributes.endswith(b'\n'),'gitattributes malformed')
    attributes_new=attributes
    repo_rows=[]
    for aggregated, group in [(True,new.get('repositories') or []),(False,new.get('not_aggregated') or [])]:
        for row in group:
            rel=row['audit_file']; data=get(f'{preview.SITE}/{ident}/{rel}')
            audit=json.loads(data)
            require(audit.get('total_commits')==row.get('total_commits'), f'audit/report commit mismatch: {rel}')
            for block in ('verified','probable'):
                expected=row.get(block) or {}
                actual=audit.get(block) or {}
                require(all(k in actual and actual[k]==v for k,v in expected.items()),f'audit/report {block} mismatch: {rel}')
            origin=(audit.get('repository') or {}).get('origin') or ''
            normalize=lambda u:u.removesuffix('/').removesuffix('.git').lower()
            require(normalize(origin)==normalize(row['url']) and origin, f'audit origin mismatch: {rel}')
            p=new_prefix+rel;add(p,data)
            if len(data)>10*1024*1024:
                attributes_new+=(p+' filter=lfs diff=lfs merge=lfs -text\n').encode()
            repo_rows.append(builder.repository_row(new,row,aggregated,p))
    repo_rows.sort(key=lambda r:r['repo'].lower())
    additions={'reports':[builder.report_row(new)],'repositories':repo_rows,'agents':builder.agent_rows(new)}
    next_tables={k:tables[k]+row_bytes(additions[k]) for k in TABLES}
    next_manifest={**manifest,'latest':ident,'reports':ids+[ident], 'rows':{k:len(rows(next_tables[k])) for k in TABLES}}
    verify_tables(next_tables,reports+[new],next_manifest)
    for k,p in TABLES.items():
        require(next_tables[k].startswith(tables[k]),f'history rewrite: {k}');add(p,next_tables[k])
    add('manifest.json',encoded(next_manifest));add('README.md',readme_update(pinned('README.md'),reports+[new]))
    if attributes_new!=attributes:add('.gitattributes',attributes_new)
    stable()
    summary['status']='ready_for_review';summary['rows_after']=next_manifest['rows'];summary['operations'].sort(key=lambda x:x['path'])
    (out/'plan.json').write_bytes(encoded(summary));return summary


def submit(out, approved_sha, get, commit):
    """Guarded adapter, no CLI or credentials. commit receives ONLY add objects.

    Future integration must provide the official HfApi.create_commit adapter
    and independently verify the resulting revision and previous inventory.
    """
    raw=(out/'plan.json').read_bytes();require(sha256(raw)==approved_sha,'plan not approved or changed')
    plan=json.loads(raw);require(plan['schema']==SCHEMA and plan['repo']==preview.REPO and plan['status']=='ready_for_review' and plan['published'] is False,'not a valid reviewed plan')
    parent=plan['parent'];require(SHA.fullmatch(parent),'invalid parent')
    require(json.loads(get(preview.INFO))['sha']==parent,'HF HEAD changed; review again')
    ident=plan['source_latest'];preview.key(ident)
    require(sha256(get(f'{preview.SITE}/latest.json'))==plan['source_sha256'],'source changed; review again')
    tree=json.loads(get(f'{preview.INFO}/revision/{parent}?blobs=true'));require(tree['sha']==parent,'wrong parent inventory')
    existing={x['rfilename']:x for x in tree['siblings']}
    seen=set(); ops=[]
    for op in plan['operations']:
        p=op['path']; require(p not in seen,'duplicate op');seen.add(p)
        is_new_raw=p==f'raw/{ident}/report.json' or re.fullmatch(r'raw/'+re.escape(ident)+r'/repos/[A-Za-z0-9_.-]+[.]json',p)
        require(p in META or is_new_raw,'unexpected path');require(not is_new_raw or p not in existing,'existing raw overwrite refused')
        f=out/'files'/p;require(f.is_file() and not f.is_symlink(),'staged file absent or symlink')
        data=f.read_bytes();require(len(data)==op['size'] and sha256(data)==op['sha256'],'staged data changed')
        if p in TABLES.values() or p=='.gitattributes':
            old=get(f'{preview.RESOLVE}/{parent}/{p}');require(p in existing and preview.ident(old,existing[p]) and data.startswith(old),'history rewrite refused')
        ops.append((p,data))
    require((set(TABLES.values())|{'README.md','manifest.json',f'raw/{ident}/report.json'}) <= seen,'incomplete reviewed plan')
    payload=dict(ops); raw_report=payload[f'raw/{ident}/report.json']
    require(sha256(raw_report)==plan['source_sha256'],'staged report does not match approved source')
    report=checked_report(raw_report,ident)
    require({p for p in seen if p.startswith('raw/')}=={f'raw/{ident}/report.json'}|{f'raw/{ident}/{p}' for p in preview.audit_refs(report)},'new raw inventory differs from report')
    old_manifest_b=get(f'{preview.RESOLVE}/{parent}/manifest.json')
    require(preview.ident(old_manifest_b,existing['manifest.json']),'old manifest digest mismatch')
    old_manifest=json.loads(old_manifest_b); next_manifest=json.loads(payload['manifest.json'])
    require(old_manifest['latest']==plan['old_latest'] and next_manifest['reports']==old_manifest['reports']+[ident] and next_manifest['latest']==ident,'manifest history rewrite refused')
    for k,p in TABLES.items():
        require(len(rows(payload[p]))==next_manifest['rows'][k],'new manifest count mismatch')
    # Optimistic concurrency must also be enforced by the remote commit operation.
    return commit(repo_id=preview.REPO,repo_type='dataset',revision='main',parent_commit=parent,additions=ops)


def verify_committed(out, confirmed_revision, get=fetch):
    """Verify a successful publisher response by rereading the resulting revision.

    This is read-only. Failure is a blocker for human review, never a retry.
    Raw historical files are checked by immutable inventory identity, not redownloaded.
    """
    require(isinstance(confirmed_revision,str) and SHA.fullmatch(confirmed_revision),'invalid returned revision')
    plan=json.loads((out/'plan.json').read_bytes())
    require(plan['repo']==preview.REPO and plan['status']=='ready_for_review','invalid plan')
    parent=plan['parent'];require(SHA.fullmatch(parent),'invalid parent')
    require(confirmed_revision!=parent,'commit did not advance')
    def inventory(rev):
        tree=json.loads(get(f'{preview.INFO}/revision/{rev}?blobs=true'));require(tree['sha']==rev,'returned revision mismatch')
        values={x['rfilename']:x for x in tree['siblings']};require(len(values)==len(tree['siblings']),'duplicate inventory')
        return values
    old=inventory(parent);new=inventory(confirmed_revision)
    changed={x['path']:x for x in plan['operations']}
    require(set(new)==set(old)|set(changed),'unexpected addition or deletion')
    for path in old.keys()-changed.keys():
        require(old[path]['blobId']==new[path]['blobId'] and old[path]['size']==new[path]['size'] and old[path].get('lfs')==new[path].get('lfs'),f'historical file changed: {path}')
    for path,op in changed.items():
        data=get(f'{preview.RESOLVE}/{confirmed_revision}/{path}')
        require(len(data)==op['size'] and sha256(data)==op['sha256'] and preview.ident(data,new[path]),f'published digest mismatch: {path}')
    return {'verified_commit':confirmed_revision,'preserved_paths':len(old.keys()-changed.keys()),'verified_added_or_updated':len(changed),'historical_raw_bytes_rechecked':False}


def publish_reviewed(out, approved_sha, token, get=fetch, api_factory=None, add_factory=None):
    """Explicit adapter for later authorized publication; never used by the CLI.

    Pass a dedicated dataset write token explicitly. Do not retry on uncertain
    results. The verified revision is returned only after full inventory checks.
    """
    require(isinstance(token,str) and token.strip(),'explicit scoped token required')
    if api_factory is None or add_factory is None:
        from huggingface_hub import HfApi, CommitOperationAdd
        api_factory=HfApi;add_factory=CommitOperationAdd
    def send(**kwargs):
        additions=kwargs.pop('additions')
        operations=[add_factory(path_in_repo=path,path_or_fileobj=data) for path,data in additions]
        api=api_factory(token=token)
        return api.create_commit(**kwargs,operations=operations,commit_message='Append reviewed Causari Survival Report',create_pr=False)
    result=submit(out,approved_sha,get,send)
    revision=getattr(result,'oid',None)
    return verify_committed(out,revision,get)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('out',type=Path);args=parser.parse_args()
    try:
        result=stage(args.out)
        print(json.dumps(result,indent=2));return 0 if result['status']=='in_sync' else 2
    except Exception as e:
        print(f'Append preview refused: {e}',file=sys.stderr);return 1

if __name__=='__main__':sys.exit(main())
