import unittest
from atlas import *
from delivery import deliver
from tempfile import TemporaryDirectory

class History(unittest.TestCase):
    def setUp(self):
        self.row=dict(scope_id='x',canonical_repo='a',resolved_repo='b',disposition='CANONICAL_LINKED',
          local='OBSERVED',remote='OBSERVED',local_observation_count=1,remote_observation_count=1,
          plf_id='PLF-1',github_issue=1,github_url='https://github.com/b/issues/1',local_digest='1'*64,
          remote_digest='a'*64,local_status='done',remote_state='closed',result='HOLD',reason='SYNC_RECEIPT_MISSING_OR_STALE')
        self.d=dict(rows=[self.row],schema='atlas.ticket-reconciliation/v1',authority=False,
            production='HOLD',status='HOLD',local_import='NOT_RUN',remote_sync='NOT_RUN',
            unexpected_scope_ids=[],source=dict(status='PASS_DELTA',revision=BASE,mismatch_count=0))
        self.e=dict(rows=[dict(id='x',repo='a',disposition='CANONICAL_LINKED')],repo_aliases={'a':'b'})
    def test_alias(self):
        index(self.d,self.e)
        self.row['resolved_repo']='c'
        with self.assertRaises(ValueError):index(self.d,self.e)
    def test_wrong_url(self):
        self.row['github_url']='https://example.org'
        with self.assertRaises(ValueError):index(self.d,self.e)
    def test_native_namespace(self):
        self.assertTrue(valid_id('NP-002','wellmanifest/new-project',{}))
        self.assertFalse(valid_id('NP-002','wellmanifest/deployment',{}))
    def test_duplicate_scope(self):
        self.d['rows']*=2
        with self.assertRaises(ValueError):index(self.d,self.e)
    def test_missing_not_failure(self):
        self.assertEqual(compare_rows(self.row,dict(self.row,remote='UNKNOWN')),['REMOTE_EVIDENCE_LOST_OR_NOT_COLLECTED'])
        self.assertEqual(compare_rows(self.row,dict(self.row,remote_state='open')),['REMOTE_REOPENED_OBSERVED'])
        self.assertEqual(classify(dict(self.row,local_status='failed')),'OBSERVED_FAILURE')
        self.assertEqual(classify(dict(self.row,remote_observation_count=2)),'DUPLICATE_OBSERVATION')
    def test_time(self):
        self.d['observed_at']='2027-01-01T00:00:00Z'
        with self.assertRaisesRegex(ValueError,'TIMELINE'):analyze(self.d,self.d,self.e)
    def test_manifest(self):
        with TemporaryDirectory() as tmp:
            r=deliver(['','','','wrong'],Path(tmp),'atlas')
            self.assertEqual(r['exit_code'],2)
            self.assertFalse(r['diagnostic_executed'] or r['acceptance'])
    def test_chain(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            for k in ('before','after'):
                z.writestr('run/'+k+'/ticket-reconciliation.json','{"before_sha256":"wrong"}')
        with self.assertRaisesRegex(ValueError,'BROKEN_CHAIN'):snapshots(buf.getvalue())
