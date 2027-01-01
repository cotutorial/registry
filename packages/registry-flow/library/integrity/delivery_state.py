"""Read-only simulated revision guard; never applies a delta."""
import json,sys,re
H=re.compile(r'[a-f0-9]{64}')
def decide(row):
 required={'base_tree_sha256','target_tree_sha256','observed_tree_sha256','archive_sha256','observed_archive_sha256','candidate','supersedes','state','observed_sibling_tree_sha256'}
 assert set(row)==required
 assert all(isinstance(row[k],str) and H.fullmatch(row[k]) for k in ('base_tree_sha256','target_tree_sha256','observed_tree_sha256','archive_sha256'))
 assert all(row[k] is None or isinstance(row[k],str) and H.fullmatch(row[k]) for k in ('observed_archive_sha256','observed_sibling_tree_sha256'))
 assert row['state'] in ('PREPARED','DELIVERED','APPLIED','OBSERVED') and isinstance(row['candidate'],str) and isinstance(row['supersedes'],str)
 tree=row['observed_tree_sha256'];archive=row['observed_archive_sha256'];discrepancy=archive is not None and archive!=row['archive_sha256'];out={'archive_discrepancy':discrepancy,'execution_authority':False,'production_gate':'HOLD'}
 if tree==row['target_tree_sha256']:action='TARGET_ALREADY_OBSERVED_NO_APPLY'
 elif row['observed_sibling_tree_sha256'] is not None and tree==row['observed_sibling_tree_sha256']:action='PRESERVE_SIBLING_PREPARE_NEXT_DELTA'
 elif tree==row['base_tree_sha256'] and not discrepancy and row['state']=='DELIVERED':action='EXACT_BASE_CANDIDATE_FOR_REVIEW'
 elif tree==row['base_tree_sha256']:action='BASE_MATCH_ARCHIVE_OR_STATE_REVIEW'
 else:action='UNKNOWN_BASE_HOLD'
 return {**out,'disposition':action}
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('usage: python3 delivery_state.py /absolute/record.json')
 print(json.dumps(decide(json.load(open(sys.argv[1]))),indent=2))
