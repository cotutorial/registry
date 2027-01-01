"""Report pins and subject context come from the trusted caller."""
import argparse
import json
import re
from pathlib import Path
from compose import sha, read, unique, check, catalog, plan

def bounded(path,pin):
    p=Path(path)
    check(p.is_file() and not p.is_symlink() and p.stat().st_size<=1000000,'file')
    data=p.read_bytes()
    check(sha(data)==pin,'pin')
    return json.loads(data,object_pairs_hook=unique)

def select(report,report_sha,input_path,input_sha,correlation,revision):
    out=dict(status='HOLD',production='HOLD',authority=False,executed=False,
             request='pinned report, exact revision and matching correlation')
    try:
        r=bounded(report,report_sha)
        check(re.fullmatch('[a-zA-Z0-9._-]{1,100}',correlation) and
              re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}',revision),'context')
        check(r['schema']=='cotutorial.anomaly/v1' and r['revision']==revision and
              r['correlation']==correlation and r['input_sha256']==input_sha,'identity')
        code=read('rules.json')[r['anomaly']]
        out['request']='recognized observation enum'
        route=read('routes.json')[code]
        key={'QUEUE_ALERT':'metrics','PR_GAP':'pull-request','READBACK_GAP':'inventory',
             'RECEIPT_GAP':'tickets'}[code]
        check(route['urn']=='urn:cotutorial:flow:'+key,'foreign')
        flow=bounded('flows/'+key+'.json',route['sha256'])
        check(flow['id']==key,'id')
        ops=plan(flow,catalog())
        out.update(route,report_sha256=report_sha,input_sha256=input_sha,
                   correlation=correlation,revision=revision)
        x=bounded(input_path,input_sha)
        check(x['correlation']==correlation and x['revision']==revision,'context')
        if code=='QUEUE_ALERT':
            check(x['runs'] and not x.get('prs') and any(v['hard']>0 or v['held']>0 or v['transient']>0 for v in x['runs']),'missing alert')
            check('queue-alerts' in [o['id'] for o in ops],'flow')
            check(sha(Path('library/metrics/metrics.py').read_bytes())=='50aeefa63b37e06902654b32d7bd57020e98109ddcafcdf3a6d6fec76282839c','handler')
            from library.metrics.metrics import compute
            result=compute(x)
        elif code=='PR_GAP':
            subject=x['subject']
            check(subject['head']==revision and subject['correlation_id']==correlation and
                  all(subject[f] for f in ('repo','ticket','pr')) and
                  all(re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}',subject[f]) for f in ('base','tested_tree')),'subject')
            check('pr-evidence' in [o['id'] for o in ops],'flow')
            check(sha(Path('library/pr-diagnosis/probe.py').read_bytes())=='b3e163e42db29b99753159881a6f975bd4f7887735a798f928bc5e4594ad06cb','handler')
            import runpy
            result=runpy.run_path('library/pr-diagnosis/probe.py')['diagnose'](x)
        else:
            return out
        out.update(status='DIAGNOSTIC_ONLY',executed=True,result=result,request='review diagnostic evidence')
    except (ValueError,TypeError,OSError,KeyError,AttributeError,RecursionError,OverflowError,IndexError):
        pass
    return out

