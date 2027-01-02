#!/usr/bin/env python3
"""Optional public, GET-only restoration of the 61 frozen #16 audit objects."""
from pathlib import Path
import concurrent.futures, json, urllib.request
import prepare as p
root=p.ROOT/'input/zenodo16'
m=(root/'MANIFEST.json').read_bytes()
p.require(p.sha(m)==p.MANIFEST16,'archive manifest mismatch')
rows=[x for x in json.loads(m)['files'] if x['path'].startswith('repos/')]
p.require(len(rows)==61 and len({x['path'] for x in rows})==61,'bad audit roster')
def one(x):
 import re
 path=x['path'];p.require(re.fullmatch(r'repos/[A-Za-z0-9_.-]+\.json',path),'invalid audit path')
 out=root/path;out.parent.mkdir(exist_ok=True)
 if out.exists():
  p.require(not out.is_symlink(),'symlink rejected');b=out.read_bytes()
 else:
  url='https://raw.githubusercontent.com/croviatrust/causari/'+p.GITHUB16+'/site/reports/survival/2026/16/'+path
  with urllib.request.urlopen(urllib.request.Request(url,method='GET'),timeout=90) as r:b=r.read(x['bytes']+1)
 p.require(len(b)==x['bytes'] and p.sha(b)==x['sha256'],'audit digest mismatch: '+path)
 if not out.exists():
  with out.open('xb') as f:f.write(b)
 return path
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:done=list(ex.map(one,rows))
print(f'{len(done)}/61 exact frozen audit objects; no remote writes')
