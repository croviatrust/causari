import unittest,json
from pathlib import Path
from reconcile import assess
E=json.loads(Path(__file__).with_name('expected.json').read_text())
def record(rid,keys=None):
    files=E['reports'][rid]['files']; keys=list(files) if keys is None else keys
    return {'conceptrecid':E['concept_id'],'submitted':False,'files':[{'filename':k,'filesize':files[k]['bytes'],'checksum':'md5:'+files[k]['md5']} for k in keys]}
class Cases(unittest.TestCase):
 def test_partial_16(self):
  x=assess(E,record('2026/16',['report.json']));self.assertEqual(x['state'],'partial_transport_match');self.assertEqual(x['report'],'2026/16');self.assertFalse(x['write_allowed'])
 def test_complete_both(self):
  for rid in E['reports']:
   x=assess(E,record(rid));self.assertTrue(x['state'].startswith('content_transport_complete'));self.assertFalse(x['write_allowed']);self.assertFalse(x['manifest_present'])
 def test_wrong_concept(self):
  d=record('2026/16');d['conceptrecid']=0;self.assertEqual(assess(E,d)['state'],'unknown_concept')
 def test_wrong_report(self):
  d=record('2026/16',['report.json']);d['files'][0]['checksum']='00'*16;self.assertEqual(assess(E,d)['state'],'unknown_identity')
 def test_conflict(self):
  d=record('2026/16');d['files'][-1]['checksum']='00'*16;self.assertEqual(assess(E,d)['state'],'conflict_stop')
 def test_extra(self):
  d=record('2026/15');d['files'].append({'key':'extra','size':1,'checksum':'00'*16});self.assertEqual(assess(E,d)['state'],'conflict_stop')
 def test_duplicate(self):
  d=record('2026/16',['report.json']);d['files']+=d['files'];self.assertEqual(assess(E,d)['state'],'invalid_inventory')
 def test_published(self):
  d=record('2026/16');d['submitted']=True;self.assertEqual(assess(E,d)['state'],'not_confirmed_unsubmitted')
 def test_missing_inventory(self):
  d=record('2026/16');del d['files'];self.assertEqual(assess(E,d)['state'],'unknown_inventory')
 def test_no_title_guess(self):
  d=record('2026/15',[]);d['title']='Causari — Survival Report #16';self.assertEqual(assess(E,d)['state'],'unknown_identity')
if __name__=='__main__':unittest.main()
