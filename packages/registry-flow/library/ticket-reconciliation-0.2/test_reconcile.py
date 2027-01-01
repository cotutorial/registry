import datetime as dt, json, pathlib, tempfile, unittest, copy
from reconcile import reconcile,report,find_source,UTC,compare_rows,compare_reports,evaluate_history,sha,load_receipts
N=dt.datetime(2027,1,1,15,tzinfo=UTC);T=N.isoformat();H='a'*64
E=[{'id':'org/repo/a','repo':'org/repo','kind':'planfile','disposition':'CANONICAL_LINKED'}]
L={'scope_id':'org/repo/a','repo':'org/repo','plf_id':'PLF-001','status':'open','github_issue':12,'source_sha256':H,'observed_at':T,'sync_observed_at':T}
G={'scope_id':'org/repo/a','repo':'org/repo','plf_id':'PLF-001','issue':12,'url':'https://github.com/org/repo/issues/12','state':'open','source_sha256':H,'observed_at':T}
R={'schema':'atlas.sync-evidence/v1','scope_id':'org/repo/a','repo':'org/repo','plf_id':'PLF-001','github_issue':12,'local_sha256':H,'remote_sha256':H,'observed_at':T,'operation':'unchanged','result':'success'}
B=json.dumps(R).encode();D=sha(B);L['sync_receipt_sha256']=D;RECEIPTS={D:R}
class Test(unittest.TestCase):
 def row(self,l=None,g=None,e=None,aliases=None,receipts=RECEIPTS):return reconcile(e or E,aliases or {},[L] if l is None else l,[G] if g is None else g,N,receipts=receipts)[0][0]
 def test_valid(self):self.assertEqual(self.row()['result'],'BOUND_DECLARED_EVIDENCE')
 def test_missing_local(self):self.assertEqual(self.row([])['reason'],'LOCAL_NOT_OBSERVED')
 def test_missing_remote(self):self.assertEqual(self.row(g=[])['reason'],'REMOTE_NOT_OBSERVED')
 def test_duplicate_local(self):self.assertEqual(self.row([L,L])['reason'],'LOCAL_DUPLICATE_OR_ROTATION')
 def test_duplicate_remote(self):self.assertEqual(self.row(g=[G,G])['reason'],'REMOTE_DUPLICATE')
 def test_conflicting_marker(self):self.assertEqual(self.row([{**L,'marker_conflict':True}])['reason'],'LOCAL_SCOPE_MARKER_CONFLICT')
 def test_wrong_repo(self):self.assertEqual(self.row(g=[{**G,'repo':'org/other'}])['reason'],'REMOTE_REPO_MISMATCH')
 def test_no_route(self):self.assertEqual(self.row([{**L,'github_issue':None}])['reason'],'LOCAL_ROUTE_UNVERIFIED')
 def test_local_only(self):self.assertEqual(self.row([{**L,'github_issue':None,'route_policy':'local_only','route_policy_sha256':H}])['reason'],'LOCAL_ONLY_POLICY_REVIEW')
 def test_stale(self):self.assertEqual(self.row([{**L,'observed_at':(N-dt.timedelta(hours=2)).isoformat()}])['reason'],'LOCAL_OBSERVATION_STALE_OR_INVALID')
 def test_future(self):self.assertEqual(self.row(g=[{**G,'observed_at':(N+dt.timedelta(seconds=1)).isoformat()}])['reason'],'REMOTE_OBSERVATION_STALE_OR_INVALID')
 def test_state_conflict(self):self.assertEqual(self.row(g=[{**G,'state':'closed'}])['reason'],'STATUS_CONFLICT')
 def test_receipt_missing(self):self.assertEqual(self.row([{**L,'sync_receipt_sha256':None}])['reason'],'SYNC_RECEIPT_MISSING')
 def test_receipt_hash_only(self):self.assertEqual(self.row(receipts={})['reason'],'SYNC_RECEIPT_BYTES_NOT_SUPPLIED')
 def test_receipt_foreign(self):self.assertEqual(self.row(receipts={D:{**R,'github_issue':99}})['reason'],'SYNC_RECEIPT_SUBJECT_MISMATCH')
 def test_receipt_file_digest(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/(D+'.json')).write_bytes(B);(p/(H+'.json')).write_bytes(B);self.assertEqual(load_receipts(p),RECEIPTS)
 def test_advisory(self):self.assertEqual(self.row(e=[{**E[0],'disposition':'ADVISORY_LINKED'}])['result'],'ADVISORY_HOLD')
 def test_slot(self):self.assertEqual(self.row(e=[{**E[0],'kind':'repo_slot','disposition':'CANDIDATE_RETAINED'}])['result'],'CANDIDATE_HOLD')
 def test_scope_collision(self):
  e=E+[{**E[0],'id':'org/repo/b'}];l=[L,{**L,'scope_id':'org/repo/b'}];g=[G,{**G,'scope_id':'org/repo/b'}];rows,_=reconcile(e,{},l,g,N);self.assertEqual([x['reason'] for x in rows],['CROSS_SCOPE_COLLISION']*2)
 def test_source_unknown(self):self.assertEqual(report(E,{},[L],[G],{'status':'UNKNOWN'},N,receipts=RECEIPTS)['status'],'HOLD')
 def test_only_declared(self):
  r=report(E,{},[L],[G],{'status':'PASS_DELTA'},N,receipts=RECEIPTS);self.assertEqual(r['status'],'DECLARED_PARITY_ONLY');self.assertFalse(r['authority']);self.assertEqual(r['remote_sync'],'NOT_RUN')
 def test_unexpected(self):self.assertEqual(report(E,{},[L,{**L,'scope_id':'other'}],[G],{'status':'PASS_DELTA'},N,receipts=RECEIPTS)['status'],'HOLD')
 def test_bad_manifest(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'DELTA-MANIFEST.json').write_text('{}');self.assertEqual(find_source(p)['status'],'HOLD')
 def test_real_set(self):
  x=json.loads(pathlib.Path(__file__).with_name('expected.json').read_text());r=report(x['rows'],x['repo_aliases'],[],[],{'status':'UNKNOWN'},N);self.assertEqual(r['coverage']['canonical_rows'],256);self.assertEqual(r['coverage']['canonical_hold'],256);self.assertEqual(len(r['rows']),386)
 def test_native_known_prefixes(self):
  for repo,pid in [('digitaltwin-run/twin','STARTER-009'),('wellmanifest/deployment','DEPL-003'),('wellmanifest/new-project','NP-101'),('wellmanifest/policy-dsl','PDSL-006'),('wellmanifest/saas-lifecycle','SAAS-004')]:
   sid=repo+'/a';e=[{'id':sid,'repo':repo,'kind':'planfile','disposition':'CANONICAL_LINKED'}];l={**L,'scope_id':sid,'repo':repo,'plf_id':pid};self.assertEqual(self.row([l],[],e=e)['local'],'OBSERVED')
 def test_native_foreign_prefix(self):self.assertEqual(self.row([{**L,'plf_id':'NP-101'}])['reason'],'LOCAL_NATIVE_ID_UNVERIFIED')
 def test_native_explicit_namespace(self):self.assertEqual(self.row([{**L,'plf_id':'NEW-101','native_id_verified':True,'native_namespace':'org/repo','native_identity_sha256':H}])['local'],'OBSERVED')
 def test_body_not_state(self):
  r=self.row([{**L,'status':'done'}],[{**G,'state':'closed','state_reason':'completed','body_status':'open'}]);self.assertEqual(r['remote_state'],'closed');self.assertTrue(r['body_state_discrepancy']);self.assertNotIn('STATUS_CONFLICT',r['gaps'])
 def test_closed_reason(self):self.assertIn('CLOSE_REASON_CONFLICT',self.row([{**L,'status':'done'}],[{**G,'state':'closed','state_reason':'not_planned'}])['gaps'])
 def test_reopened_even_same_class(self):
  a=self.row([{**L,'status':'done'}],[{**G,'state':'closed'}]);b=self.row();changes=compare_rows(a,b);self.assertIn('LOCAL_TERMINAL_TO_ACTIVE',changes);self.assertIn('REMOTE_REOPENED_OBSERVED',changes)
 def test_lost_coverage_not_reopen(self):
  a=self.row();b=self.row(g=[]);self.assertEqual(compare_rows(a,b),['REMOTE_EVIDENCE_LOST_OR_NOT_COLLECTED','BINDING_EVIDENCE_LOST_OR_NOT_COLLECTED'])
 def test_replay_non_monotonic(self):
  a=report(E,{},[L],[G],{'status':'PASS_DELTA','revision':'x'},N,receipts=RECEIPTS)
  with self.assertRaises(ValueError):compare_reports(a,copy.deepcopy(a))
 def test_equal_snapshots_reopen_in_timeline(self):
  a=self.row();lo=(N-dt.timedelta(minutes=1)).isoformat();event={'scope_id':E[0]['id'],'source':'github','repo':'org/repo','issue':12,'event_id':'reopen-1','at':T,'source_sha256':H,'event':'reopened'};h=evaluate_history([a],{'events':[event]},lo,T);self.assertEqual(len(h['observed_reopen_events']),1);self.assertEqual(h['history_coverage'],'UNKNOWN')
 def test_missing_history_unknown(self):self.assertEqual(evaluate_history([self.row()],{},(N-dt.timedelta(minutes=1)).isoformat(),T)['history_coverage'],'UNKNOWN')
 def test_remote_claim_collision_without_remote_rows(self):
  e=E+[{**E[0],'id':'org/repo/b'}];ls=[L,{**L,'scope_id':'org/repo/b','plf_id':'PLF-002'}];rows,_=reconcile(e,{},ls,[],N);self.assertEqual([x['reason'] for x in rows],['CROSS_SCOPE_COLLISION']*2)
if __name__=='__main__':unittest.main()
