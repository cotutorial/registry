"""Verbatim 0.2 qualifier functions from reconcile.py lines 37-49 and 133-149."""
import re
SHA=re.compile('[a-f0-9]{64}')
# Observed native formats, limited to their qualified repositories. Other formats require explicit native namespace evidence.
PREFIXES={'digitaltwin-run/twin':{'STARTER'},'wellmanifest/deployment':{'DEPL'},'wellmanifest/new-project':{'NP'},'wellmanifest/policy-dsl':{'PDSL'},'wellmanifest/saas-lifecycle':{'SAAS'}}
NATIVE_ID=re.compile(r'^[A-Za-z][A-Za-z0-9_-]{0,47}-[0-9]{1,12}$')
STATES={'open','in_progress','review','blocked','done','canceled','cancelled','failed'}; TERMINAL={'done','canceled','cancelled'}

def valid_id(pid,repo,l):
 if not isinstance(pid,str) or not NATIVE_ID.fullmatch(pid):return False
 prefix=pid.rsplit('-',1)[0]
 if prefix=='PLF' or prefix in PREFIXES.get(repo,set()):return True
 # A new prefix needs an explicitly supplied native identity receipt, not just a format match.
 return l.get('native_id_verified') is True and l.get('native_namespace')==repo and SHA.fullmatch(str(l.get('native_identity_sha256',''))) is not None

def digest(x):return isinstance(x,str) and SHA.fullmatch(x) is not None
def compare_rows(old,new):
 # A coverage drop is not a state change. State changes are separate from binding class.
 changes=[]
 if old.get('local')=='OBSERVED' and new.get('local')=='OBSERVED':
  if (old.get('resolved_repo'),old.get('plf_id'))!=(new.get('resolved_repo'),new.get('plf_id')):changes.append('LOCAL_IDENTITY_CHANGED')
  elif old.get('local_status') in TERMINAL and new.get('local_status') not in TERMINAL:changes.append('LOCAL_TERMINAL_TO_ACTIVE')
  elif old.get('local_status')!=new.get('local_status'):changes.append('LOCAL_STATUS_CHANGED')
 elif old.get('local')=='OBSERVED':changes.append('LOCAL_EVIDENCE_LOST_OR_NOT_COLLECTED')
 if old.get('remote')=='OBSERVED' and new.get('remote')=='OBSERVED':
  if (old.get('resolved_repo'),old.get('github_issue'))!=(new.get('resolved_repo'),new.get('github_issue')):changes.append('REMOTE_IDENTITY_CHANGED')
  elif old.get('remote_state')=='closed' and new.get('remote_state')=='open':changes.append('REMOTE_REOPENED_OBSERVED')
  elif old.get('remote_state')!=new.get('remote_state'):changes.append('REMOTE_STATE_CHANGED')
 elif old.get('remote')=='OBSERVED':changes.append('REMOTE_EVIDENCE_LOST_OR_NOT_COLLECTED')
 if old.get('result')=='BOUND_DECLARED_EVIDENCE' and new.get('result')!='BOUND_DECLARED_EVIDENCE':changes.append('BINDING_EVIDENCE_LOST_OR_NOT_COLLECTED')
 if old.get('result')!='BOUND_DECLARED_EVIDENCE' and new.get('result')=='BOUND_DECLARED_EVIDENCE':changes.append('NEWLY_OBSERVED_BINDING_NOT_CREATION')
 if old.get('sync_receipt_sha256') and new.get('sync_receipt_sha256') and old['sync_receipt_sha256']!=new['sync_receipt_sha256']:changes.append('RECEIPT_CHANGED_REVIEW')
 return changes or ['NO_OBSERVED_CHANGE']
