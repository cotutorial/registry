"""Pure read-only qualification on explicitly supplied redacted PR observations.
Not an approval, executor, or a mechanism to change controls.
"""
import json,argparse,pathlib,re,hashlib,datetime
P=pathlib.Path
SHA=re.compile(r'^[0-9a-f]{64}$')
GIT=re.compile(r'^[0-9a-f]{40,64}$')
def pair(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError('duplicate key')
  d[k]=v
 return d
def diagnose(x):
 if x.get('schema')!='atlas.pr-evidence/v1' or x.get('source') not in ('FIXTURE','EXPLICIT_READBACK'):raise ValueError('schema')
 gaps=[]
 def gap(stage,why):gaps.append({'stage':stage,'reason':why})
 s=x.get('subject',{})
 if not isinstance(s,dict) or not all(isinstance(s.get(k),str) and GIT.fullmatch(s[k]) for k in ('base','head','tested_tree')):gap('subject','EXACT_REVISION_MISSING')
 for k in ('repo','ticket','pr','correlation_id'):
  if not s.get(k):gap('subject','IDENTITY_MISSING_'+k.upper())
 c=x.get('contract',{})
 if not isinstance(c,dict):c={}
 if not isinstance(c.get('tutorial_sha256'),str) or not SHA.fullmatch(c['tutorial_sha256']) or not str(c.get('tutorial_urn','')).startswith('urn:'):gap('contract','TUTORIAL_REFERENCE_MISSING')
 if not isinstance(c.get('profile_sha256'),str) or not SHA.fullmatch(c['profile_sha256']) or c.get('observed_required_profile') is not True:gap('contract','REQUIRED_PROFILE_UNVERIFIED')
 required=c.get('required_checks')
 if not isinstance(required,list) or not required or not all(isinstance(t,str) and t for t in required) or len(required)!=len(set(required)):required=[];gap('contract','REQUIRED_CHECKS_UNKNOWN')
 checks=x.get('checks',[])
 if not isinstance(checks,list) or len(checks)>100:raise ValueError('check bound')
 for name in required:
  rs=[r for r in checks if isinstance(r,dict) and r.get('name')==name and r.get('subject')==s]
  if len(rs)!=1:gap('checks','MISSING_OR_AMBIGUOUS_CHECK');continue
  r=rs[0]
  if r.get('result')!='PASS':gap('checks','REQUIRED_CHECK_NOT_PASS')
  if not isinstance(r.get('evidence_sha256'),str) or not SHA.fullmatch(r['evidence_sha256']):gap('checks','EVIDENCE_DIGEST_MISSING')
  if r.get('fresh') is not True:gap('checks','FRESHNESS_UNVERIFIED')
  if not isinstance(r.get('environment_sha256'),str) or not SHA.fullmatch(r['environment_sha256']):gap('checks','ENVIRONMENT_UNVERIFIED')
 # Preserve supplemental failures independently and never call them permissible.
 for r in checks:
  if isinstance(r,dict) and r.get('result')=='FAIL' and r.get('name') not in required:gap('checks','SUPPLEMENTAL_FAILURE_REVIEW_REQUIRED')
 review=x.get('independent_review',{})
 if not isinstance(review,dict) or review.get('subject')!=s or review.get('observed_signature_verified') is not True or review.get('status')!='APPROVED':gap('review','INDEPENDENT_APPROVAL_UNVERIFIED')
 if not isinstance(x.get('merge_observation'),dict) or x['merge_observation'].get('observed') is not True or x['merge_observation'].get('subject')!=s:gap('merge','MERGE_OBSERVATION_MISSING')
 if not isinstance(x.get('outcome'),dict) or x['outcome'].get('subject')!=s or x['outcome'].get('verified') is not True:gap('outcome','EFFECT_NOT_VERIFIED')
 return {'schema':'atlas.pr-evidence-diagnostic/v1','source':x['source'],'first_gap':gaps[0] if gaps else None,'gaps':gaps,'status':'HOLD' if gaps else 'DECLARED_EVIDENCE_COMPLETE','production':'HOLD','authority':False,'dispatch':False,'merge':False,'note':'Structural triage only. Declared flags are not independently authenticated here.'}
def main():
 a=argparse.ArgumentParser();a.add_argument('--input',type=P,default=P(__file__).with_name('fixture.json'));args=a.parse_args();p=args.input
 if p.is_symlink() or not p.is_file() or p.stat().st_size>1000000:raise ValueError('input bound')
 b=p.read_bytes();r=diagnose(json.loads(b,object_pairs_hook=pair));r['input_sha256']=hashlib.sha256(b).hexdigest();print(json.dumps(r,sort_keys=True));print('ATLAS_PROBE_FINISHED pr-evidence')
if __name__=='__main__':main()
