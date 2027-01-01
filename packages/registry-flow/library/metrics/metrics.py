"""Read-only metrics of explicitly supplied, minimized evidence. No network or execution."""
import argparse, datetime as dt, json, statistics, hashlib, pathlib
P=pathlib.Path
def pairs(xs):
 d={}
 for k,v in xs:
  if k in d: raise ValueError('duplicate key')
  d[k]=v
 return d
def duration(a,b):
 try:
  x=(dt.datetime.fromisoformat(b.replace('Z','+00:00'))-dt.datetime.fromisoformat(a.replace('Z','+00:00'))).total_seconds()
  return x if x>=0 else None
 except (ValueError,TypeError,AttributeError):return None
def med(xs):
 xs=[v for v in xs if v is not None];return {'n':len(xs),'median_seconds':statistics.median(xs) if xs else None}
def compute(x):
 if x.get('schema')!='atlas.metrics-input/v1' or x.get('source') not in ('FIXTURE','EXPLICIT_READBACK'):raise ValueError('schema')
 prs=x.get('prs',[]);runs=x.get('runs',[])
 if not isinstance(prs,list) or not isinstance(runs,list) or len(prs)>500 or len(runs)>500:raise ValueError('bounds')
 ids=[(p['repo'],p['n'],p['head']) for p in prs]
 if len(ids)!=len(set(ids)):raise ValueError('duplicate subject')
 approval=[];wait=[];no_review=0;bad=[];actors={}
 for p in prs:
  actor=p.get('merged_by','UNKNOWN');actors[actor]=actors.get(actor,0)+1
  rev=[r for r in p.get('review',[]) if r.get('h')==p['head'] and r.get('s')=='APPROVED' and r.get('u')=='ifuri-validator-agent[bot]']
  if not rev:no_review+=1
  else:
   t=max(r['t'] for r in rev);a=duration(t,p.get('merged_at'));approval.append(a)
   onedev=[s for s in p.get('status',[]) if s.get('c')=='onedev/local-verify' and s.get('s')=='success'];wait.append(duration(max(s['t'] for s in onedev),t) if onedev else None)
  if any(s.get('c')=='onedev/local-verify' and s.get('s')=='failure' for s in p.get('status',[])):bad.append({'repo':p['repo'],'pr':p['n'],'head':p['head'],'required_check_status':'UNKNOWN','recommendation':'COMPARE_REQUIRED_CONTROL_CONTRACT'})
 seen=set();hard=0;held=0;transient=0
 for r in runs:
  if type(r.get('heartbeat')) is not int or r['heartbeat'] in seen:raise ValueError('duplicate/invalid heartbeat')
  seen.add(r['heartbeat'])
  if any(type(r.get(k)) is not int or r[k]<0 for k in ('hard','held','transient')):raise ValueError('invalid alert count')
  hard+=r['hard']>0;held+=r['held'];transient+=r['transient']
 result={'schema':'atlas.metrics-result/v1','source':x['source'],'cohort_id':x.get('cohort_id','UNKNOWN'),'pr_count':len(prs),'merge_actor_counts':actors,'approval_to_merge':med(approval),'onedev_success_to_approval':med(wait),'queue_start':'UNKNOWN','missing_exact_review':no_review,'non_green_onedev':bad,'scheduler':{'observations':len(runs),'runs_with_hard':hard,'held_reported_sum':held,'transient_reported_sum':transient,'distinct_tickets':'UNKNOWN'},'effect':'UNKNOWN','recommendation':'COLLECT_EXACT_RUNTIME_AND_COMPARABLE_TICKET_OUTCOME','authority':False,'dispatch':False,'merge':False,'production':'HOLD'}
 return result
def main():
 a=argparse.ArgumentParser();a.add_argument('--input',type=P,default=P(__file__).with_name('fixture.json'));args=a.parse_args();p=args.input
 if p.is_symlink() or not p.is_file() or p.stat().st_size>1000000:raise ValueError('input bound')
 b=p.read_bytes();r=compute(json.loads(b,object_pairs_hook=pairs));r['sha256_input']=hashlib.sha256(b).hexdigest();print(json.dumps(r,sort_keys=True));print('ATLAS_PROBE_FINISHED metrics')
if __name__=='__main__':main()
