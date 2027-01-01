"""Historical metadata comparison only. No archive extraction or runtime dispatch."""
from collections import Counter
from datetime import datetime
import io
import zipfile
import json
from pathlib import Path
from compose import check, sha, unique, read, plan, catalog
from qualifier import compare_rows, valid_id, digest, STATES

EXPECTED='990f9f3d46971aa30e4ac727c51ab7fd190b363e4ee19b245255f04c05a8a575'
BASE='r6.106-20270101-140712Z'
REASONS={
 'LOCAL_ROUTE_MISSING':'ROUTE_UNVERIFIED',
 'REMOTE_NOT_OBSERVED':'REMOTE_ABSENT',
 'REMOTE_IDENTITY_OR_FRESHNESS_UNVERIFIED':'REMOTE_IDENTITY',
 'SYNC_RECEIPT_MISSING_OR_STALE':'RECEIPT_GAP',
 'LOCAL_IDENTITY_OR_FRESHNESS_UNVERIFIED':'LOCAL_IDENTITY',
 'LOCAL_DUPLICATE':'DUPLICATE_OBSERVATION',
 'REMOTE_DUPLICATE':'DUPLICATE_OBSERVATION',
 'LOCAL_NOT_OBSERVED':'LOCAL_ABSENT',
}

def decode(data):
    return json.loads(data,object_pairs_hook=unique)

def file_bytes(path,pin,limit):
    p=Path(path)
    check(p.is_file() and not p.is_symlink() and p.stat().st_size<=limit,'SIZE')
    with p.open('rb') as f:
        b=f.read(limit+1)
    check(len(b)<=limit and sha(b)==pin,'PIN')
    return b

def snapshots(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        check(len(names)<=512 and len(names)==len(set(names)),'MEMBERS')
        reports=[]
        roots=set()
        for kind in ('before','after'):
            hits=[n for n in names if n.endswith('/'+kind+'/ticket-reconciliation.json')]
            check(len(hits)==1,'MISSING_OR_AMBIGUOUS')
            name=hits[0]
            roots.add(name.split('/')[0])
            check(len(name.split('/'))==3 and z.getinfo(name).file_size<=4000000,'MEMBER')
            reports.append(z.read(name))
        check(len(roots)==1,'MIXED_RUN')
    a,b=map(decode,reports)
    check(b['before_sha256']==sha(reports[0]),'BROKEN_CHAIN')
    return a,b,[sha(v) for v in reports]

def index(d,expected):
    check(d['schema']=='atlas.ticket-reconciliation/v1' and d['authority'] is False and
          d['production']==d['status']=='HOLD' and d['remote_sync']==d['local_import']=='NOT_RUN'
          and d['unexpected_scope_ids']==[],'BOUNDARY')
    src=d['source']
    check(src['status']=='PASS_DELTA' and src['revision']==BASE and src['mismatch_count']==0,'BASE')
    rows={r['scope_id']:r for r in d['rows']}
    check(len(rows)==len(d['rows'])==len(expected['rows']),'DUPLICATE_OR_MISSING')
    for e in expected['rows']:
        r=rows[e['id']]
        repo=expected['repo_aliases'].get(e['repo'],e['repo'])
        check((r['canonical_repo'],r['resolved_repo'],r['disposition'])==(e['repo'],repo,e['disposition']),'ALIAS')
        if e['disposition']!='CANONICAL_LINKED':
            continue
        check(r['result']=='HOLD' and r['reason'] in REASONS,'CLASS')
        for side in ('local','remote'):
            count=r[side+'_observation_count']
            check(type(count)==int and 0<=count<=100 and r[side] in ('UNKNOWN','OBSERVED'),'COUNT')
            if r[side]=='OBSERVED':
                check(count==1 and digest(r[side+'_digest']),'OBSERVATION')
        if r['reason']=='REMOTE_NOT_OBSERVED':
            check(r['remote_observation_count']==0,'CONFLICT')
        if r['reason']=='SYNC_RECEIPT_MISSING_OR_STALE':
            check(r['remote']==r['local']=='OBSERVED','MISSING_SUBJECT')
        if r['local']=='OBSERVED':
            check(valid_id(r['plf_id'],repo,{}) and r['local_status'] in STATES,'LOCAL_ID')
        if r['remote']=='OBSERVED':
            issue=r['github_issue']
            check(type(issue)==int and issue>0 and r['remote_state'] in ('open','closed')
                  and r['github_url']==f'https://github.com/{repo}/issues/{issue}','REMOTE_ID')
    return rows

def classify(r):
    if max(r['local_observation_count'],r['remote_observation_count'])>1:
        return 'DUPLICATE_OBSERVATION'
    if r['local']=='OBSERVED' and r['local_status']=='failed':
        return 'OBSERVED_FAILURE'
    if r['reason']=='LOCAL_IDENTITY_OR_FRESHNESS_UNVERIFIED':
        if valid_id(r['plf_id'],r['resolved_repo'],{}) and not r['plf_id'].startswith('PLF-'):
            return 'NATIVE_ID_HISTORY'
    return REASONS[r['reason']]

def analyze(a,b,expected):
    times=[datetime.fromisoformat(d['observed_at']) for d in (a,b)]
    check(all(t.utcoffset() is not None for t in times) and times[0]<times[1],'TIMELINE')
    old,new=index(a,expected),index(b,expected)
    followup=Counter()
    changes=Counter()
    counts=Counter()
    reasons=Counter()
    routes=Counter()
    rules=read('rules.json')
    for sid,r in new.items():
        if r['disposition']!='CANONICAL_LINKED':
            continue
        prior=old[sid]
        check(r['prior_result']==prior['result'],'PRIOR')
        for change in compare_rows(prior,r):
            changes[change]+=1
            if change in ('REMOTE_REOPENED_OBSERVED','LOCAL_TERMINAL_TO_ACTIVE'):
                followup['REOPENED']+=1
            elif change.endswith('IDENTITY_CHANGED'):
                followup[change.removesuffix('_CHANGED')]+=1
            elif 'EVIDENCE_LOST' in change:
                followup['HISTORY_GAP']+=1
        counts['canonical']+=1
        counts['alias_bound']+=r['canonical_repo']!=r['resolved_repo']
        counts['reported_id_or_state_differences']+=any(prior.get(k)!=r.get(k) for k in
            ('plf_id','github_issue','local_status','remote_state','resolved_repo'))
        for side in ('local','remote'):
            counts[side+'_observed']+=r[side+'_observation_count']>0
            counts[side+'_strict']+=r[side]=='OBSERVED'
        kind=classify(r)
        reasons[kind]+=1
        routes[rules[kind]]+=1
    check(counts['canonical']==256,'SCOPE')
    return dict(schema='cotutorial.atlas-readback/v1',base=BASE,counts=counts,primary=reasons,
        routes=routes,transitions=changes,additional_rules=followup,observed_at=[d['observed_at'] for d in (a,b)],
        event_at=None,complete_receipts_verified=0,production='HOLD',acceptance=False,
        history_coverage='TWO_OBSERVATIONS_ONLY',flow_executed=False,native_operations=0)

def qualify(args,receipt,root):
    archive,pin,expected_path,manifest=args
    check(manifest==receipt['manifest_sha256'],'MANIFEST')
    adoption=read('adoption.json')
    check(adoption['version']=='0.4' and adoption['io']=='tellmesh.uri2flow.io-contract/v1'
          and adoption['registry']=='cotutorial.artifacts/registry/v1','CONTRACT')
    for name,h in adoption['files'].items():
        check(sha(Path(name).read_bytes())==h,'DRIFT')
    expected=decode(file_bytes(expected_path,EXPECTED,2000000))
    data=file_bytes(archive,pin,16000000)
    receipt.update(input_sha256=pin,source_kind='HISTORICAL_READBACK',correlation='atlas-'+pin[:32])
    a,b,hashes=snapshots(data)
    receipt.update(report_sha256=hashes[1],before_sha256=hashes[0],observed_at=b['observed_at'])
    if (root/('seen-atlas-'+hashes[1])).exists():
        raise FileExistsError
    result=analyze(a,b,expected)
    bindings={}
    assets=catalog()
    for code in sorted(set(result['routes'])|{read('rules.json')[k] for k in result['additional_rules']}):
        route=read('routes.json')[code]
        k=route['urn'].split(':')[-1]
        entry=adoption['flows'][k]
        check(entry['sha256']==route['sha256'] and entry['urn']==route['urn'],'ROUTE')
        f=decode(file_bytes(entry['locator'],route['sha256'],100000))
        plan(f,assets)
        bindings[code]=dict(route,steps=[dict(urn=n['ref'],revision=n['pin']) for n in f['nodes']])
    marker=root/('seen-atlas-'+hashes[1])
    with marker.open('x') as stream:
        stream.write(receipt['run_id'])
    receipt.update(selected=True,rule='ATLAS_METADATA',flow=bindings,diagnostic_executed=True,
                   diagnostic_exit=0,handler='historical metadata comparison',revision=BASE)
    receipt['gaps'].extend(['EVENT_TIME_UNAVAILABLE','NO_VERIFIED_COMPLETE_RECEIPTS','NO_CONTINUOUS_HISTORY'])
    return result
