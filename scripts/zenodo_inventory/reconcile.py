"""Offline, read-only assessment of a Zenodo draft inventory. No network or writes."""
import argparse, json, re
from pathlib import Path

def normalize_files(entries):
    """Compare only transport metadata; never follow links or return raw rows."""
    if not isinstance(entries,list):
        raise ValueError("unknown inventory")
    observed={}
    for entry in entries:
        if not isinstance(entry,dict):
            raise ValueError("invalid inventory")
        name=entry.get('filename',entry.get('key'))
        size=entry.get('filesize',entry.get('size'))
        md5=str(entry.get('checksum','')).lower().removeprefix('md5:')
        if not isinstance(name,str) or not name or name in observed or not isinstance(size,int) or isinstance(size,bool) or size<0 or not re.fullmatch(r'[0-9a-f]{32}',md5):
            raise ValueError("invalid inventory")
        observed[name]=(size,md5)
    return observed


def assess(expected, draft):
    # Do not infer identity from a title (a new draft may inherit it).
    if str(draft.get('conceptrecid', '')) != str(expected['concept_id']):
        return {'state':'unknown_concept','write_allowed':False}
    if draft.get('submitted') is not False:
        return {'state':'not_confirmed_unsubmitted','write_allowed':False}
    entries=draft.get('files')
    if not isinstance(entries,list):
        return {'state':'unknown_inventory','write_allowed':False}
    try:
        observed=normalize_files(entries)
    except ValueError:
        return {'state':'invalid_inventory','write_allowed':False}
    identities=[rid for rid, v in expected['reports'].items() if observed.get('report.json')==(v['files']['report.json']['bytes'],v['files']['report.json']['md5'])]
    if len(identities)!=1:
        return {'state':'unknown_identity','report_json_present':'report.json' in observed,'files':len(observed),'write_allowed':False}
    rid=identities[0]; target=expected['reports'][rid]['files']; matches=sorted(k for k in target if observed.get(k)==(target[k]['bytes'],target[k]['md5'])); missing=sorted(k for k in target if k not in observed); conflicts=sorted(k for k in target if k in observed and k not in matches); extra=sorted(set(observed)-set(target)-{'MANIFEST.json'})
    if conflicts or extra: state='conflict_stop'
    elif missing: state='partial_transport_match'
    else: state='content_transport_complete_verify_manifest_and_sha256'
    # MD5 is only the transport checksum, never a proof of publication or a grant to write.
    return {'state':state,'report':rid,'matched_files':len(matches),'missing_files':len(missing),'conflicts':len(conflicts),'extra_files':len(extra),'manifest_present':'MANIFEST.json' in observed,'write_allowed':False}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('draft_json',type=Path);cli.add_argument('--expected',type=Path,default=Path(__file__).with_name('expected.json'));a=cli.parse_args();print(json.dumps(assess(json.loads(a.expected.read_text()),json.loads(a.draft_json.read_text())),indent=2))
