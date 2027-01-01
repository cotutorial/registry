import json,sys,re,datetime as dt,hashlib,math,statistics,collections,pathlib
P=pathlib.Path;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n'
C=json.loads(P('EVENT-CONTRACT.json').read_text());K=set(C['allowed_event_kinds']);A={'event_id','handoff_id','kind','at','artifact_sha','scope','ticket','reason'}
PAIRS=[('HANDOFF_SENT','HANDOFF_RECEIVED'),('HANDOFF_RECEIVED','VERIFIED'),('VERIFIED','TASK_QUEUED'),('TASK_QUEUED','TASK_STARTED'),('TASK_STARTED','WORK_DONE'),('WORK_DONE','RESULT_SENT'),('RESULT_SENT','RESULT_RECEIVED')]
def load():
 p=P('events.json');assert p.stat().st_size<=C['max_bytes'];raw=p.read_bytes();doc=json.loads(raw);assert set(doc)=={'schema','coverage','source','events'} and doc['schema']==C['schema'] and doc['coverage'] in C['coverage'] and doc['source'] in C['source'];assert isinstance(doc['events'],list) and len(doc['events'])<=C['max_events'];seen={};dupes=0
 for e in doc['events']:
  assert isinstance(e,dict) and {'event_id','handoff_id','kind','at'}<=set(e)<=A and e['kind'] in K
  for k in ('event_id','handoff_id','scope','ticket'):
   if k in e:assert isinstance(e[k],str) and re.fullmatch(r'[A-Za-z0-9._:-]{1,96}',e[k])
  if 'artifact_sha' in e:assert re.fullmatch(r'[a-f0-9]{64}',e['artifact_sha'])
  if 'reason' in e:assert e['reason'] in C['reason']
  t=dt.datetime.fromisoformat(e['at'].replace('Z','+00:00'));assert t.tzinfo is not None
  if e['event_id'] in seen:assert seen[e['event_id']][1]==e,'conflicting event id';dupes+=1
  else:seen[e['event_id']]=(t,e)
 return doc,sorted(seen.values(),key=lambda x:x[0]),dupes,H(raw)
def groups(rows):
 g=collections.defaultdict(list)
 for t,e in rows:g[e['handoff_id']].append((t,e))
 return g

def stats(xs):
 return {'count':len(xs),'median_s':round(statistics.median(xs),3) if xs else None,'p95_s':round(sorted(xs)[math.ceil(len(xs)*.95)-1],3) if xs else None}
def integrity(d,r,n,h):return {'input_sha256':h,'unique_events':len(r),'identical_replays':n,'coverage':d['coverage'],'source':d['source'],'status':'OBSERVED_NOT_ACCEPTED'}
def flow(d,r,n,h):
 g=groups(r);out=[]
 for x,y in PAIRS:
  vals=[];missing=0;unordered=0;multiple=0;no_start=0
  for seq in g.values():
   a=[t for t,e in seq if e['kind']==x];b=[t for t,e in seq if e['kind']==y]
   if not a:
    if b:no_start+=1
    continue
   if not b:missing+=1;continue
   if len(a)>1 or len(b)>1:multiple+=1;continue
   if b[0]<a[0]:unordered+=1;continue
   vals.append((b[0]-a[0]).total_seconds())
  out.append({'from':x,'to':y,**stats(vals),'missing_end':missing,'missing_start':no_start,'clock_or_order_conflict':unordered,'ambiguous_multiple':multiple})
 return {'coverage':d['coverage'],'handoffs_observed':len(g),'intervals':out}
def evidence(d,r,n,h):
 out=collections.Counter();g=groups(r)
 for seq in g.values():
  for a,b in [('HANDOFF_SENT','HANDOFF_RECEIVED'),('HANDOFF_RECEIVED','VERIFIED'),('RESULT_SENT','RESULT_RECEIVED')]:
   left=[e for _,e in seq if e['kind']==a];right=[e for _,e in seq if e['kind']==b]
   key=a+'__'+b
   if len(left)!=1 or len(right)!=1:out[key+':UNKNOWN']+=1;continue
   x,y=left[0],right[0]
   if not x.get('artifact_sha') or not y.get('artifact_sha'):out[key+':UNKNOWN']+=1
   elif x['artifact_sha']==y['artifact_sha']:out[key+':MATCH']+=1
   else:out[key+':MISMATCH']+=1
  scopes={e['scope'] for _,e in seq if 'scope'in e};out['scope_conflict' if len(scopes)>1 else 'scope_unknown' if not scopes else 'scope_consistent']+=1
 return {'coverage':d['coverage'],'counts':dict(out),'no_identity_or_acceptance_inferred':True}
def friction(d,r,n,h):
 counts=collections.Counter(e['kind'] for _,e in r);reasons=collections.Counter(e.get('reason','UNKNOWN') for _,e in r if e['kind'] in ('BLOCKED','QUESTION','CONTEXT_MISS'));g=groups(r);waits=[];open_blocks=0;ambiguous=0
 for seq in g.values():
  pending=None
  for t,e in seq:
   if e['kind']=='BLOCKED':
    if pending is not None:ambiguous+=1
    else:pending=t
   if e['kind']=='UNBLOCKED':
    if pending is None:ambiguous+=1
    else:waits.append((t-pending).total_seconds());pending=None
  if pending is not None:open_blocks+=1
 return {'coverage':d['coverage'],'counts':dict(counts),'reasons':dict(reasons),'observed_block_duration':stats(waits),'open_blocks':open_blocks,'ambiguous_block_events':ambiguous,'status_request_per_handoff':round(counts['STATUS_REQUEST']/len(g),3) if g else None,'human_interventions_not_inferred':True}
F={'integrity':integrity,'flow':flow,'evidence':evidence,'friction':friction}
if __name__=='__main__':
 s=sys.argv[1];r=F[s](*load());P(s+'.json').write_text(J(r));print('COMM_PROBE_FINISHED '+s)
