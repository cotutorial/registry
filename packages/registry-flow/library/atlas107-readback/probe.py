#!/usr/bin/env python3
"""Bounded local evidence summarizer. All outputs local; no repository or provider writes."""
import time
import argparse,csv,datetime as dt,hashlib,importlib.metadata as md,io,json,pathlib,re,shutil,subprocess,sys,zipfile,stat
P=pathlib.Path;H=lambda b:hashlib.sha256(b).hexdigest();J=lambda x:json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
MAX_FILE=32*1024*1024
class Scope:
 def __init__(self,path):
  self.path=P(path); self.z=None
  if self.path.is_symlink():raise ValueError('symlink input')
  if self.path.is_file():
   self.z=zipfile.ZipFile(self.path); infos=self.z.infolist();ns=[x.filename for x in infos if not x.is_dir()];self.names=set(ns)
   if len(ns)!=len(self.names) or any(x.file_size>MAX_FILE or stat.S_ISLNK(x.external_attr>>16) for x in infos):raise ValueError('archive limit or unsafe member')
  elif self.path.is_dir(): self.names=None
  else:raise ValueError('scope absent')
 def get(self,n):
  if n.startswith('/') or '..' in n.split('/') or '\\' in n:raise ValueError('unsafe path')
  if self.z:return self.z.read(n)
  f=self.path/n
  if any(k.is_symlink() for k in [f,*[self.path/P(*P(n).parts[:i]) for i in range(1,len(P(n).parts))]]) or f.stat().st_size>MAX_FILE:raise ValueError('unsafe member')
  return f.read_bytes()
 def close(self):
  if self.z:self.z.close()
def open_json(scope,n):return json.loads(scope.get(n))
def verify_index(scope,ref,expect):
 raw=scope.get(ref);idx=json.loads(raw);assert H(raw)==expect,'inventory digest mismatch';assert 0<len(idx)<=20000
 for n,h in idx.items():
  if H(scope.get(n))!=h:raise ValueError('inventory member mismatch')
 if scope.names is not None and scope.names!=set(idx)|{ref}:raise ValueError('inventory scope mismatch')
 return idx

def owner(path,expected):
 with zipfile.ZipFile(path) as z:
  infos=z.infolist();names=[x.filename for x in infos if not x.is_dir()]
  if len(names)!=len(set(names)) or len(names)>500 or any(x.file_size>MAX_FILE or stat.S_ISLNK(x.external_attr>>16) or '..' in x.filename.split('/') or '\\' in x.filename or x.filename.startswith('/') for x in infos):raise ValueError('owner archive unsafe')
  indexes=[n for n in names if n.endswith('/index.json') or n=='index.json'];assert len(indexes)==1
  ref=indexes[0];prefix=ref.rsplit('/',1)[0]+'/' if '/' in ref else '';raw=z.read(ref);assert H(raw)==expected,'owner index digest mismatch';m=json.loads(raw)
  assert set(names)=={prefix+k for k in m}|{ref};assert all(H(z.read(prefix+k))==v for k,v in m.items());
  return {k:z.read(prefix+k) for k in ('summary.json','sources.json','events.csv','review.json','controls.json','runtime.json','matrix-summary.json') if prefix+k in names}

def event_summary(raw,ids,start,end):
 lo=dt.datetime.fromisoformat(start);hi=dt.datetime.fromisoformat(end);assert lo.tzinfo and hi.tzinfo and lo<hi
 seen=set();counts={};done=set();created=set();unknown=0
 for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
  h=row.get('hash','');pid=row.get('proposal_id','')
  if pid not in ids or not re.fullmatch('[a-f0-9]{64}',h) or not row.get('store') or not row.get('ticket'):unknown+=1;continue
  k=(row['store'],row['ticket'],h)
  if k in seen:continue
  seen.add(k)
  try:t=dt.datetime.fromisoformat(row['utc']);inside=lo<=t<=hi
  except (ValueError,TypeError):unknown+=1;continue
  if not inside:continue
  kind=row['kind'];counts[kind]=counts.get(kind,0)+1
  if kind=='ticket.create':created.add(pid)
  if kind=='ticket.status_change' and row.get('prior')!='DONE' and row.get('status')=='DONE':done.add(pid)
 return {'schema':'atlas.event-projection-review/v1','window_start':start,'window_end':end,'bounds':'inclusive (v31 replay)','event_counts':counts,'unique_created_ids':len(created),'unique_done_ids':len(done),'unknown_rows':unknown,'distinct_events_all_windows':len(seen),'authority':False,'semantics':'Owner-reported event projection, integrity checked; not raw journal completeness, signature or runtime acceptance.'}

def bounded(cmd,timeout):
 start=time.monotonic();state='EXITED';exit_code=None;out=b'';err=b''
 try:
  r=subprocess.run(cmd,capture_output=True,timeout=timeout,check=False);exit_code=r.returncode;out=r.stdout;err=r.stderr
  if len(out)>MAX_FILE:state='OUTPUT_TOO_LARGE'
 except subprocess.TimeoutExpired as e:state='TIMEOUT';out=e.stdout or b'';err=e.stderr or b''
 except OSError:state='EXEC_UNAVAILABLE'
 return {'stdout':out if state=='EXITED' else b'','meta':{'status':state,'exit':exit_code,'elapsed_seconds':round(time.monotonic()-start,3),'timeout_seconds':timeout,'stdout_bytes':len(out),'stderr_bytes':len(err),'stdout_sha256':H(out),'stderr_sha256':H(err)}}

def bind_review(rows,deep):
 """Bind exactly existing criterion IDs to historical qualifier, never acceptance."""
 expected={cid:r['scope_id'] for r in rows for cid in r['criterion_ids']};assert len(expected)==sum(len(r['criterion_ids']) for r in rows)
 if deep is None:return rows
 assert deep['status']=='OBSERVATION_ONLY' and deep['execution_authority'] is False and deep['formal_acceptance']==0
 quals={}
 for q in deep['criteria']:
  cid=q['criterion_id'];assert cid in expected and cid not in quals and q['task_id']==expected[cid] and q['review'] in ('UNKNOWN','GAP_ON_FIXTURE') and q['initial_base'] in ('NO','UNKNOWN')
  quals[cid]=q
 assert set(quals)==set(expected)
 return [{**r,'historical_evidence':{'criteria':[{ 'id':cid,'review':quals[cid]['review'],'initial_base':quals[cid]['initial_base'],'scope_revision':quals[cid]['scope_revision'],'source_available':quals[cid]['source_available']} for cid in r['criterion_ids']],'source_observation_sha256':deep['source_archive_sha256'],'formal_acceptance':0,'status':'REVIEW_ONLY'}} for r in rows]

def cfg():return json.loads(P('config.json').read_text())
def check_wheel(path,reference):
 if not path:return {'status':'NOT_RUN','expected_sha256':reference['wheel_sha256']}
 f=P(path)
 if not f.is_file() or f.is_symlink() or f.stat().st_size>MAX_FILE:return {'status':'HOLD_INVALID_FILE'}
 digest=H(f.read_bytes())
 return {'status':'BYTE_MATCH_ONLY' if digest==reference['wheel_sha256'] and f.name==reference['wheel'] else 'HOLD_MISMATCH','sha256':digest,'expected_sha256':reference['wheel_sha256'],'bytes':f.stat().st_size,'installed':False}

def write(name,o):P(name).write_text(J(o),encoding='utf-8')
def step(which):
 c=cfg();w=f'development/walidacja/{c["scope_dir"]}/';s=Scope(c['atlas'])
 try:
  if which=='inventory':
   i=verify_index(s,w+'file-inventory.json',c['inventory_sha']);ledger=open_json(s,w+'PROPOSAL-CONTINUITY.json')['entries'];ids=[x['id'] for x in ledger];assert len(ids)==len(set(ids));write('inventory.json',{'schema':'atlas.inventory-check/v1','status':'PASS','files':len(i)+1,'entries':len(ledger),'inventory_sha256':c['inventory_sha'],'authority':False})
  elif which=='history':
   ledger=open_json(s,w+'PROPOSAL-CONTINUITY.json')['entries'];ids={x['id'] for x in ledger};
   if not c.get('owner_report'):write('history.json',{'status':'NOT_RUN','reason':'owner report not supplied','authority':False});return
   data=owner(c['owner_report'],c['owner_index_sha']);refs=json.loads(data['sources.json']);source_idx=refs.get('inventory');allowed=set(c['allowed_owner_inventory']);assert source_idx in allowed,'owner report not bound to known previous/current inventory'
   if 'events.csv' not in data:write('history.json',{'status':'UNKNOWN','reason':'no event projection','authority':False});return
   rep=event_summary(data['events.csv'],ids,c['start'],c['end']);rep.update(status='OBSERVATION_ONLY',owner_index_sha256=c['owner_index_sha'],source_inventory=source_idx);write('history.json',rep)
  elif which=='context':
   reg=open_json(s,w+'AUDIT-TOOL-REGISTRY.json');tool=[]
   for r in reg['profiles']:
    name=r['repo'].split('/')[-1]
    try: version=md.version(name)
    except md.PackageNotFoundError:version='UNKNOWN'
    tool.append({'repository':r['repo'],'distribution_version':version,'native_qualification':'NOT_RUN'})
   for n in ('cotutorial','subactor','heyasa','koru','willman','wellman','planfile','uri2flow','uribus','urtlog','tutops'):
    if n not in [x['repository'].split('/')[-1] for x in tool]:
     try:version=md.version(n)
     except md.PackageNotFoundError:version='UNKNOWN'
     tool.append({'repository':n,'distribution_version':version,'entry_present':bool(shutil.which(n)),'native_qualification':'NOT_RUN'})
   for row in tool:
    n=row['repository'].split('/')[-1];entry=shutil.which(n);row.update(entry_present=bool(entry),distribution_environment='probe_python_only',path_cli_actual_version='UNKNOWN',same_environment='UNKNOWN')
    if entry and c.get('cli_versions') and n in {'planfile','wellman','cotutorial','projan','tutops'}:
     try:
      proc=subprocess.run([entry,'--version'],capture_output=True,timeout=10,check=False);raw=proc.stdout;row['path_version_exit']=proc.returncode
      if proc.returncode==0 and len(raw)<=4096:
       text=raw.decode('utf-8','replace');versions=re.findall(r'(?<![A-Za-z0-9])v?([0-9]+\.[0-9]+\.[0-9]+(?:[a-zA-Z0-9.+-]{0,20})?)(?![A-Za-z0-9])',text)
       if len(set(versions))==1:row['path_cli_actual_version']=versions[0]
     except (OSError,subprocess.TimeoutExpired):row['path_version_exit']='BLOCKED_OR_TIMEOUT'
   write('context.json',{'schema':'atlas.tool-context/v1','status':'OBSERVATION_ONLY','tools':tool,'authority':False,'network':False,'note':'distribution_version is probe interpreter metadata; PATH version is a separate optional allowlisted probe; no same-environment inference'})
  elif which=='native-local':
   report={'schema':'atlas.native-local-observation/v1','status':'OBSERVATION_ONLY','planfile':{'status':'NOT_RUN'},'projan':{'status':'NOT_RUN'},'authority':False,'native_sync':'NOT_RUN','observed_at':dt.datetime.now(dt.timezone.utc).isoformat(),'capture':'No raw stdout/stderr or host paths in return'}
   root=c.get('local_root');proot=c.get('projan_root')
   if root:
    tool=shutil.which('planfile');scope={'scope':'explicit_local_root','depth':2,'max_directories':5000,'budget_seconds':35}
    if tool:
     h=bounded([tool,'sync','fleet-audit','--help'],10);report['planfile']={**scope,'help_probe':h['meta'],'status':'UNSUPPORTED_CLI'}
     if h['meta']['status']!='EXITED':report['planfile']['status']=h['meta']['status']
     elif h['meta']['exit']!=0:report['planfile']['status']='HELP_NONZERO_EXIT'
     elif b'--max-directories' in h['stdout'] and b'--summary' in h['stdout']:
      result=bounded([tool,'sync','fleet-audit',root,'--depth','2','--max-directories','5000','--summary'],35);report['planfile'].update(result_probe=result['meta'],status=result['meta']['status']);
      if result['meta']['status']=='EXITED':
       if result['meta']['exit']!=0:report['planfile']['status']='NONZERO_EXIT'
       else:
        try:
         d=json.loads(result['stdout']);assert d.get('schema')=='planfile.fleet-audit/v1-proposal' and d.get('execution_allowed') is False and d.get('remote_reads')==d.get('remote_writes')==0
         report['planfile'].update(status='OBSERVATION_ONLY',stores=d.get('stores'),visited_directories=d.get('visited_directories'),bounded_complete=d.get('scan_complete_within_declared_bounds'),counts=d.get('counts'),scope_limitations=d.get('scope_limitations'))
        except (ValueError,TypeError,AttributeError,AssertionError):report['planfile']['status']='OUTPUT_CONTRACT_MISMATCH'
    else:report['planfile']={**scope,'status':'TOOL_UNAVAILABLE'}
   if proot:
    tool=shutil.which('projan-export');scope={'scope':'explicit_project_root','budget_seconds':35}
    if tool and not P.cwd().is_relative_to(P(proot).resolve()):
     result=bounded([tool,'--root',proot,'--output',str(P.cwd()/'projan-local.json')],35);report['projan']={**scope,'result_probe':result['meta'],'status':result['meta']['status']}
     if result['meta']['status']=='EXITED':
      if result['meta']['exit']!=0:report['projan']['status']='NONZERO_EXIT'
      elif not P('projan-local.json').is_file():report['projan']['status']='OUTPUT_MISSING'
      elif P('projan-local.json').stat().st_size>MAX_FILE:report['projan']['status']='OUTPUT_TOO_LARGE'
      else:
       try:
        raw=P('projan-local.json').read_bytes();d=json.loads(raw);assert d.get('schema')=='projan.project-report/v1' and d.get('code_executed') is False and d.get('runtime')=='NOT_RUN';report['projan'].update(status='OBSERVATION_ONLY',report_sha256=H(raw),function_count=len(d.get('functions',[])),partial_errors=len(d.get('partial_errors',[])))
       except (OSError,ValueError,TypeError,AttributeError,AssertionError):report['projan']['status']='OUTPUT_CONTRACT_MISMATCH'
    else:report['projan']={**scope,'status':'TOOL_UNAVAILABLE' if not tool else 'OUTPUT_INSIDE_PROJECT_HOLD'}
   context=P('context.json')
   if context.is_file():
    tools=json.loads(context.read_text()).get('tools',[])
    for key in ('planfile','projan'):
     for t in tools:
      if t['repository'].split('/')[-1]==key:report[key]['tool_identity']={'distribution_version':t.get('distribution_version','UNKNOWN'),'path_cli_actual_version':t.get('path_cli_actual_version','UNKNOWN'),'same_environment':'UNKNOWN'};break
   write('native-local.json',report)
  elif which=='plan':
   review=open_json(s,w+'CRITERION-REVIEW-V30.json')['records']; ledger=open_json(s,w+'PROPOSAL-CONTINUITY.json')['entries']; ids={e['id'] for e in ledger};assert all(x['task'] in ids for x in review)
   rows=[{'scope_id':x['task'],'priority':x['priority'],'observed_state':x['state'],'criterion_ids':x['criterionIds'],'decision':'REVIEW_EXISTING','reason':'text membership and historical evidence qualification; no new authority'} for x in review]
   try:deep=open_json(s,w+'R695-CRITERION-DEEP-REVIEW.json')
   except (FileNotFoundError,KeyError):deep=None
   rows=bind_review(rows,deep)
   write('review-plan.json',{'schema':'atlas.review-plan/v1','status':'HOLD','candidates':rows,'execution_authority':False,'native_import':'NOT_RUN','native_sync':'NOT_RUN','remote_write':False,'next':'Use native authorized Planfile proposal reconciliation with current exact baseline; separate policy checks, conflict isolation and readback. No automatic import.'})
  elif which=='release':
   refs=open_json(s,w+'RELEASE-OBSERVATIONS.json');obs={}
   for name,x in refs['packages'].items():obs[name]=check_wheel(c.get(name+'_wheel'),x)
   history=open_json(s,w+'R695-CONTINUATION-165746Z.json')
   write('release-evidence.json',{'schema':'atlas.release-evidence/v1','wheels':obs,'historical_review_count':history['exact_criterion_ids_and_hashes'],'historical_review_is_current_acceptance':False,'source_parity':'NOT_RUN','installed_runtime':'UNKNOWN','authority':False,'production_gate':'HOLD'})
  else:raise ValueError('unknown probe')
 finally:s.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['inventory','history','context','native-local','plan','release']);a=p.parse_args();step(a.stage);print('ATLAS_PROBE_FINISHED '+a.stage)
