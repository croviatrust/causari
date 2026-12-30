import json,unittest,hashlib,urllib.error,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import zenodo_deposit as z
B=b'crovia fixture';KEY='a.json';BUCKET='https://example.invalid/bucket';DEP=42
M={'key':KEY,'size':len(B),'checksum':'md5:'+hashlib.md5(B).hexdigest()}
F={'filename':KEY,'filesize':len(B),'checksum':hashlib.md5(B).hexdigest()}
class Recovery(unittest.TestCase):
 def upload(self,events,attempts=3):
  with patch.object(z,'http',side_effect=events) as h,patch('time.sleep'):
   answer=z._upload_verified(DEP,BUCKET,KEY,B,attempts);return answer,[x.args[0] for x in h.call_args_list]
 def test_valid(self):self.assertEqual(self.upload([(201,M)]),((True,None),['PUT']))
 def test_504_committed(self):self.assertEqual(self.upload([(504,{}),(200,[F])]),((True,None),['PUT','GET']))
 def test_504_absent_then_success(self):self.assertEqual(self.upload([(504,{}),(200,[]),(201,M)]),((True,None),['PUT','GET','PUT']))
 def test_timeout_committed(self):self.assertEqual(self.upload([TimeoutError(),(200,[F])]),((True,None),['PUT','GET']))
 def test_wrong_file(self):
  r,c=self.upload([(504,{}),(200,[dict(F,checksum='wrong')])]);self.assertFalse(r[0]);self.assertEqual(c,['PUT','GET'])
 def test_unknown_draft(self):
  r,c=self.upload([(504,{}),(503,{})]);self.assertFalse(r[0]);self.assertEqual(c,['PUT','GET'])
 def test_auth_failure(self):
  r,c=self.upload([(403,{})]);self.assertFalse(r[0]);self.assertEqual(c,['PUT'])
 def test_rate_limit(self):
  r,c=self.upload([(429,{})]);self.assertFalse(r[0]);self.assertEqual(c,['PUT'])
 def test_success_without_identity(self):
  r,c=self.upload([(201,{}),(200,[])]);self.assertFalse(r[0]);self.assertEqual(c,['PUT','GET'])
 def test_bounded(self):
  r,c=self.upload([(504,{}),(200,[])]*3);self.assertFalse(r[0]);self.assertEqual(c,['PUT','GET']*3)
 def test_no_retry_newversion(self):
  with patch.object(z,'http',return_value=(504,{})) as h:
   pub,err=z.deposit({'a.json':B},{},77);self.assertIsNone(pub);self.assertEqual(err['step'],'newversion');self.assertEqual(h.call_count,1)
 def test_no_retry_publish(self):
  dep={'id':DEP,'links':{'bucket':BUCKET},'files':[]}
  with patch.object(z,'http',side_effect=[(201,dep),(201,M),(200,{}),(504,{})]) as h:
   pub,err=z.deposit({'a.json':B},{},None);self.assertIsNone(pub);self.assertEqual(err['step'],'publish');self.assertEqual([x.args[0] for x in h.call_args_list],['POST','PUT','PUT','POST'])
 def test_parent(self):
  env={"concept_id":22863966,"reports":{"2026/01":{"id":22863966,"published_at":"2026-09-20T08:00:00Z"},"2026/14":{"id":25221048,"published_at":"2026-12-14T22:42:00Z"}}};self.assertEqual(z._parent_for_new_version(env),25221048);self.assertNotEqual(z._parent_for_new_version(env),env["concept_id"])
 def test_parent_incomplete(self):
  with self.assertRaises(ValueError):z._parent_for_new_version({'concept_id':1,'reports':{}})
 def test_first_deposit(self):self.assertIsNone(z._parent_for_new_version({'concept_id':None,'reports':{}}))
if __name__=='__main__':unittest.main(verbosity=2)
