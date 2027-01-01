"""Compile references only. Never import code from library/."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def unique(pairs):
    result = dict(pairs)
    check(len(result)==len(pairs), 'duplicate JSON key')
    return result

def read(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)

def revision(row):
    return 'sha256:'+sha(json.dumps({k:v for k,v in row.items() if k!='revision'},sort_keys=True).encode())

def catalog(native=False, archive=None):
    path='projection/assets.json'
    if native:
        from wellmanifest_registry import load_projection
        entries=load_projection(path,root='.',spec_path='steps.registry.policy',
            check_sources=True,expected_target_schema='cotutorial.artifacts/registry/v1').entries
    else:
        entries=read(path)['entries']
    assets={}
    for e in entries:
        name=e['source_path']
        p=Path(name)
        check(re.fullmatch(r'library/[a-z0-9.-]+/[A-Za-z0-9_.-]+',name)
              and '..' not in p.parts and not any(x.is_symlink() for x in [p,*p.parents]),'path')
        check(name not in assets and e['uri']=='artifact://'+name and e['effects']==['read'],'entry')
        assets[name]=sha(p.read_bytes())
        check('sha256:'+assets[name]==e['content_sha256'],'asset drift')
    if archive:
        check(sha(Path(archive).read_bytes())==read('sources.json')['library/ticket-reconciliation-0.2/selfcheck.py'][2],'archive pin')
    result={}
    ids=set()
    used=set()
    for a in read('steps.json'):
        k,u=a['id'],a['urn']
        expected='urn:uritime:urt:artifact-graph:cotutorial:pr-evidence:v1' if k=='urt-pr' else 'urn:cotutorial:atlas:'+k
        check(re.fullmatch('[a-z0-9-]+',k) and u==expected and k not in ids and u not in result,'identity')
        check(revision(a)==a['revision'],'revision drift')
        check(a['definition'] in assets and a['definition'] in a['assets'],'definition')
        for name,digest in a['assets'].items():
            if name=='zip:ticket-reconciliation-0.2/reconcile.py':
                if archive:
                    with zipfile.ZipFile(archive) as z:
                        check(sha(z.read(name[4:]))==digest,'external pin')
                continue
            check(name in assets and assets[name]==digest,'asset pin')
            used.add(name)
        check(a['logic_urn']==u+':logic:v1' and a['uri']=='proc://cotutorial/tutorial/verify/v1','logic')
        ids.add(k)
        result[u]=a
    check(used==set(assets),'unbound assets')
    return result

def plan(flow,index):
    check(re.fullmatch('[a-z0-9-]+',flow['id']) and flow['nodes'],'flow')
    pending={}
    for n in flow['nodes']:
        u=n['ref']
        check(u in index and u not in pending and n['gate']=='evidence-required','unknown or duplicate')
        a=index[u]
        check(n['pin']==a['revision']==revision(a),'stale pin')
        deps=n['depends_on']
        check(isinstance(deps,list) and len(set(deps))==len(deps),'edges')
        pending[u]=set(deps)
    ops=[]
    done=set()
    while pending:
        ready=sorted(u for u,d in pending.items() if d<=done)
        check(ready,'cycle or missing predecessor')
        for u in ready:
            a=index[u]
            deps=sorted(pending.pop(u))
            for key in ('inputs_urn','outputs_urn'):
                check(a.get(key)=='urn:cotutorial:evidence:v1','missing or incompatible evidence')
            check(all(index[d]['outputs_urn']==a['inputs_urn'] for d in deps),'edge mismatch')
            op={k:a[k] for k in ('id','uri','inputs_urn','outputs_urn','logic_urn')}
            ops.append(dict(op,inputs=['evidence'],outputs=['evidence'],runtimeRef=a['revision'],
                            depends_on=[index[d]['id'] for d in deps]))
            done.add(u)
    return ops

def generate(flow,ops):
    from cotutorial.uri2flow_adapter import import_uri2flow_graph
    try:
        from uri2flow.io_contract import validate_and_export_graph
    except ModuleNotFoundError:
        from io_contract import validate_and_export_graph
    export=validate_and_export_graph(source=flow['id'],version='1.0.0',operations=ops,require_urn_metadata=True)
    # Keep upstream digest intact. Attach dependency edges only on the import copy.
    graph={k:v for k,v in export.items() if k!='export_sha256'}
    graph['operations']=[dict(o,depends_on=s['depends_on']) for o,s in zip(export['operations'],ops,strict=True)]
    check(graph['operations']==ops,'export drift')
    if '--contract' in sys.argv:
        from cotutorial import uri2flow_adapter as adapter
        adapter._reject_authority_claims(graph)
        key,title,summary,steps,edges=adapter._extract_io_contract(graph)
        adapter._validate_dag_and_continuity(steps,edges,require_edge_urn_continuity=True)
        tutorial=dict(schema='cotutorial.tutorial/v1',id=key,title=title,summary=summary,steps=steps,generator=adapter.URI2FLOW_ADAPTER_SCHEMA)
        return dict(export=export,adapter=dict(tutorial=tutorial,qualification='CONTRACT_ONLY'))
    report=import_uri2flow_graph(graph,allowed_runtime_refs=[o['runtimeRef'] for o in ops]).to_dict()
    check(report['metadata_only'] and not report['executed'] and not report['execution_allowed'],'authority')
    return dict(export=export,adapter=report)

def run(native=False,archive=None):
    index=catalog(native,archive)
    out=Path('output')
    out.mkdir(exist_ok=True)
    for path in sorted(Path('flows').glob('*.json')):
        flow=read(path)
        check(flow['id']==path.stem,'flow id')
        ops=plan(flow,index)
        fixture=Path('fixtures')/(path.stem+'.json')
        if native:
            result=generate(flow,ops)
        else:
            result=read(fixture)
            check(result['operations']==ops and result['export']['source']==path.stem,'rebuild with --native')
        result.update(operations=ops,production='HOLD',gate='evidence-required')
        (out/path.name).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        md='```json\n'+json.dumps(result['adapter']['tutorial'],indent=2,sort_keys=True)+'\n```\n'
        (out/(path.stem+'.cotutorial.md')).write_text('# '+path.stem+' · metadata only · HOLD\n\n'+md)
        print(path.stem,len(ops),('contract only' if '--contract' in sys.argv else 'native') if native else 'fixture replay','HOLD')

if __name__=='__main__':
    run('--native' in sys.argv,sys.argv[sys.argv.index('--archive')+1] if '--archive' in sys.argv else None)
