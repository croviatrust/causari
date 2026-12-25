import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import survival_dataset_append as a
import survival_dataset as b
import survival_dataset_weekly_preview as p

REV='a'*40

def report(n):
    rid=f'2026/{n:02d}'
    stats={'commits':5,'introduced':10,'surviving':7,'survival_rate':.7}
    return {'id':rid,'number':n,'date':f'2026-12-{n:02d}','title':f'Report {n}','schema':'causari.survival_report.v1','method':{'version':'v6'},'repositories':[{'repo':'owner/example','url':'https://github.com/owner/example','total_commits':7,'audit_file':'repos/owner__example.json','verified':stats,'probable':{},'coverage':{'method':'v6'}}],'not_aggregated':[],'by_agent':{'agent':stats},'aggregate':{'repositories':1},'doi':None}

def audit(r):
    row=r['repositories'][0];return {'repository':{'origin':row['url']},'total_commits':row['total_commits'],'verified':{**row['verified'],'below_floor':False},'probable':{}}

class MockOrigin:
    def __init__(self):
        self.old=report(1);self.new=report(2);self.current=self.old;self.rev=REV;self.reads=0;self.change_head_after=None
        rid=self.old['id']; raw=f'raw/{rid}/';self.remote={raw+'report.json':a.encoded(self.old),raw+self.old['repositories'][0]['audit_file']:a.encoded(audit(self.old)),
            'manifest.json':a.encoded({'schema':b.SCHEMA,'reports':[rid],'latest':rid,'rows':{'reports':1,'repositories':1,'agents':1},'source':'https://causari.dev/reports/survival/','method':'https://causari.dev/method'}),
            a.TABLES['reports']:a.row_bytes([b.report_row(self.old)]),
            a.TABLES['repositories']:a.row_bytes([b.repository_row(self.old,self.old['repositories'][0],True,raw+self.old['repositories'][0]['audit_file'])]),
            a.TABLES['agents']:a.row_bytes(b.agent_rows(self.old)),
            'README.md':b'---\nlicense: cc-by-4.0\n---\n- Reports included: old\n- Repositories in the latest report: old\n- Latest report: old\nPRESERVE THIS CUSTOM TEXT\n', '.gitattributes':b'# preserve rules\n','extra.txt':b'preserve unrelated file\n'}
        self.bad_digest=None;self.site_override={};self.calls=[]
    def get(self,url):
        self.calls.append(url)
        if url==p.INFO:
            self.reads+=1
            return a.encoded({'sha':('b'*40 if self.change_head_after is not None and self.reads>=self.change_head_after else self.rev)})
        if url==f'{p.INFO}/revision/{REV}?blobs=true':
            return a.encoded({'sha':REV,'siblings':[{'rfilename':k,'size':len(v),'blobId':hashlib.sha1(f'blob {len(v)}\0'.encode()+v).hexdigest()} for k,v in self.remote.items()]})
        prefix=f'{p.RESOLVE}/{REV}/'
        if url.startswith(prefix):
            k=url[len(prefix):];return self.remote[k]+(b'changed' if k==self.bad_digest else b'')
        if url in self.site_override:return self.site_override[url]
        if url==f'{p.SITE}/latest.json':return a.encoded(self.current)
        if url==f'{p.SITE}/{self.old["id"]}/report.json':return a.encoded(self.old)
        if url==f'{p.SITE}/{self.new["id"]}/report.json':return a.encoded(self.new)
        if url==f'{p.SITE}/{self.new["id"]}/repos/owner__example.json':return a.encoded(audit(self.new))
        raise AssertionError(f'unexpected read {url}')

class AppendTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.out=Path(self.tmp.name)/'out';self.m=MockOrigin()
    def ready(self):
        self.m.current=self.m.new;return a.stage(self.out,self.m.get)
    def approve(self):return a.sha256((self.out/'plan.json').read_bytes())
    def test_same_id_is_noop(self):
        plan=a.stage(self.out,self.m.get);self.assertEqual(plan['status'],'in_sync');self.assertEqual(plan['operations'],[]);self.assertFalse(self.out.exists());self.assertNotIn(f'{p.RESOLVE}/{REV}/raw/2026/01/repos/owner__example.json',self.m.calls)
    def test_new_report_preserves_all_history(self):
        plan=self.ready();self.assertEqual(plan['status'],'ready_for_review');paths={x['path'] for x in plan['operations']};self.assertNotIn('extra.txt',paths);self.assertFalse(any(x.startswith('raw/2026/01/') for x in paths));self.assertEqual(plan['rows_after'],{'reports':2,'repositories':2,'agents':2});
        for path in a.TABLES.values():self.assertTrue((self.out/'files'/path).read_bytes().startswith(self.m.remote[path]));
        self.assertIn(b'PRESERVE THIS CUSTOM TEXT',(self.out/'files/README.md').read_bytes());self.assertIn(b'DOI pending deposit',(self.out/'files/README.md').read_bytes());self.assertNotIn('.gitattributes',paths)
    def test_missing_table_refused(self):
        del self.m.remote[a.TABLES['agents']];self.assertRaisesRegex(ValueError,'missing data/agents',a.stage,self.out,self.m.get)
    def test_missing_historical_audit_refused(self):
        del self.m.remote['raw/2026/01/repos/owner__example.json'];self.assertRaisesRegex(ValueError,'historical audit missing',a.stage,self.out,self.m.get)
    def test_pinned_digest_mismatch_refused(self):
        self.m.bad_digest=a.TABLES['reports'];self.assertRaisesRegex(ValueError,'pinned digest mismatch',a.stage,self.out,self.m.get)
    def test_duplicate_rows_refused(self):
        k=a.TABLES['agents'];self.m.remote[k]*=2;self.assertRaisesRegex(ValueError,'identity mismatch',a.stage,self.out,self.m.get)
    def test_stale_historical_source_refused(self):
        self.m.site_override[f'{p.SITE}/2026/01/report.json']=b'changed';self.assertRaisesRegex(ValueError,'historical report changed',a.stage,self.out,self.m.get)
    def test_head_changed_during_stage(self):
        self.m.change_head_after=2;self.assertRaisesRegex(ValueError,'HF HEAD changed',a.stage,self.out,self.m.get)
    def test_candidate_existing_raw_refused(self):
        self.m.remote['raw/2026/02/report.json']=b'existing';self.assertRaisesRegex(ValueError,'new report path already exists',self.ready)
    def test_no_skipped_report(self):
        self.m.new=report(3);self.assertRaisesRegex(ValueError,'non-consecutive',self.ready)
    def test_new_report_mismatched_audit(self):
        x=audit(self.m.new);x['total_commits']=999;self.m.site_override[f'{p.SITE}/2026/02/repos/owner__example.json']=a.encoded(x);self.assertRaisesRegex(ValueError,'commit mismatch',self.ready)
    def test_counts_only_matching_wrong_repo_refused(self):
        x=audit(self.m.new);x['repository']['origin']='https://github.com/other/repo';self.m.site_override[f'{p.SITE}/2026/02/repos/owner__example.json']=a.encoded(x);self.assertRaisesRegex(ValueError,'origin mismatch',self.ready)
    def test_new_report_source_mismatch_refused(self):
        self.m.site_override[f'{p.SITE}/2026/02/report.json']=b'changed';self.assertRaisesRegex(ValueError,'latest and dated',self.ready)
    def test_existing_output_directory_refused(self):
        self.out.mkdir();self.assertRaisesRegex(ValueError,'output already exists',self.ready)
    def test_submit_with_reviewed_digest_and_parent(self):
        self.ready();calls=[];r=a.submit(self.out,self.approve(),self.m.get,lambda **kw:calls.append(kw) or 'simulated');self.assertEqual(r,'simulated');self.assertEqual(len(calls),1);self.assertEqual(calls[0]['parent_commit'],REV);self.assertEqual(calls[0]['repo_id'],p.REPO);self.assertNotIn('deletions',calls[0]);self.assertFalse(any(k.startswith('raw/2026/01') for k,v in calls[0]['additions']));self.assertEqual(calls[0]['revision'],'main')
    def test_submit_stale_head_refused_without_commit(self):
        self.ready();self.m.rev='b'*40;self.assertRaisesRegex(ValueError,'HF HEAD changed',a.submit,self.out,self.approve(),self.m.get,lambda **k:self.fail('commit called'))
    def test_submit_wrong_plan_digest_refused(self):
        self.ready();self.assertRaisesRegex(ValueError,'plan not approved',a.submit,self.out,'0'*64,self.m.get,lambda **k:self.fail('commit called'))
    def test_submit_payload_changed_refused(self):
        self.ready();(self.out/'files/manifest.json').write_bytes(b'changed');self.assertRaisesRegex(ValueError,'staged data changed',a.submit,self.out,self.approve(),self.m.get,lambda **k:self.fail('commit called'))
    def test_submit_changed_source_refused(self):
        self.ready();self.m.current=self.m.old;self.assertRaisesRegex(ValueError,'source changed',a.submit,self.out,self.approve(),self.m.get,lambda **k:self.fail('commit called'))
    def test_submit_generated_historical_replacement_refused(self):
        plan=self.ready();fname='raw/2026/01/report.json';data=b'x';path=self.out/'files'/fname;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);plan['operations'].append({'path':fname,'size':1,'sha256':a.sha256(data)});(self.out/'plan.json').write_bytes(a.encoded(plan));self.assertRaisesRegex(ValueError,'unexpected path',a.submit,self.out,self.approve(),self.m.get,lambda **k:self.fail('commit called'))


    def committed_fixture(self):
        plan=self.ready();revision='c'*40
        new={**self.m.remote,**{op['path']:(self.out/'files'/op['path']).read_bytes() for op in plan['operations']}}
        def get(url):
            if url==f'{p.INFO}/revision/{revision}?blobs=true':
                return a.encoded({'sha':revision,'siblings':[{'rfilename':k,'size':len(v),'blobId':hashlib.sha1(f'blob {len(v)}\0'.encode()+v).hexdigest()} for k,v in new.items()]})
            if url.startswith(f'{p.RESOLVE}/{revision}/'):return new[url.split(f'/{revision}/',1)[1]]
            return self.m.get(url)
        return revision,new,get
    def test_postcommit_inventory_verified(self):
        revision,new,get=self.committed_fixture();result=a.verify_committed(self.out,revision,get);self.assertEqual(result['verified_commit'],revision);self.assertEqual(result['verified_added_or_updated'],7);self.assertFalse(result['historical_raw_bytes_rechecked'])
    def test_postcommit_unexpected_deleted_path_refused(self):
        revision,new,get=self.committed_fixture();del new['extra.txt'];self.assertRaisesRegex(ValueError,'unexpected addition or deletion',a.verify_committed,self.out,revision,get)
    def test_postcommit_historical_change_refused(self):
        revision,new,get=self.committed_fixture();new['raw/2026/01/report.json']=b'changed';self.assertRaisesRegex(ValueError,'historical file changed',a.verify_committed,self.out,revision,get)
    def test_postcommit_changed_new_payload_refused(self):
        revision,new,get=self.committed_fixture();new['raw/2026/02/report.json']=b'changed';self.assertRaisesRegex(ValueError,'published digest mismatch',a.verify_committed,self.out,revision,get)


    def test_publisher_mocked_official_api(self):
        from types import SimpleNamespace
        revision,new,get=self.committed_fixture();captured=[]
        class FakeAPI:
            def __init__(self,token):self.token=token
            def create_commit(self,**kwargs):captured.append(kwargs);return SimpleNamespace(oid=revision)
        result=a.publish_reviewed(self.out,self.approve(),'test-only-not-a-real-token',get,FakeAPI,lambda **kw:kw)
        self.assertEqual(result['verified_commit'],revision);self.assertEqual(len(captured),1);self.assertEqual(captured[0]['parent_commit'],REV);self.assertEqual(captured[0]['repo_id'],p.REPO);self.assertTrue(all('path_or_fileobj' in op for op in captured[0]['operations']));self.assertFalse(any(op['path_in_repo'].startswith('raw/2026/01') for op in captured[0]['operations']))
    def test_publisher_without_explicit_token_refused(self):
        self.ready();self.assertRaisesRegex(ValueError,'explicit scoped token',a.publish_reviewed,self.out,self.approve(),'',self.m.get,lambda **k:self.fail('api invoked'),lambda **k:self.fail('add invoked'))

if __name__=='__main__':unittest.main()
