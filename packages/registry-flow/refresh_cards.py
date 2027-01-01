from compose import *
pin=lambda path:sha(Path(path).read_bytes())
contracts=['steps.registry.policy','projection/assets.json','projection/assets.json.meta.json','steps.json','routes.json','versions','evidence.schema.json','choose.py','compose.py','rules.json','delivery.py','start.sh','sample/pr-projection.json','atlas.py','qualifier.py','readback.schema.json','event.schema.json']
m=dict(schema='cotutorial.local-manifest/v1',version='0.4',production='HOLD',
       registry='cotutorial.artifacts/registry/v1',io='tellmesh.uri2flow.io-contract/v1',
       procedure='proc://cotutorial/tutorial/verify/v1',files={p:pin(p) for p in contracts},flows={})
notes={
'inventory':('Plan only','Review alias history and distinguish missing observations from failures. Obtain the exact base digest, complete inventory, event order and latest accepted receipt. Reject ambiguous history.'),
'metrics':('One local queue computation, up to 500 runs','Compare native and replay pins before using aggregates. Require unique heartbeat and nonnegative counts. Merge latency and comparable outcome evidence remain unmeasured by queue diagnosis.'),
'pull-request':('One local PR diagnosis, up to 100 checks','Require event and observation timestamps independently. Bind base, head, tested tree, required profile and fresh checks to the same subject. Collect independent Validator and the URT report digest.'),
'tickets':('Plan only','Verify native namespace, remote node, reopen events and duplicate history. Supply exact archive 0.2, expected inventory, identity receipt bytes and accepted history. Resolve conflicts before any external action.')}
for code,r in read('routes.json').items():
 k=r['urn'].split(':')[-1]
 f='flows/'+k+'.json'
 assert pin(f)==r['sha256']
 m['flows'][k]=dict(r,anomaly=code,locator=f,contract_export=read('fixtures/'+k+'.json')['export']['export_sha256'],fixture_sha256=pin('fixtures/'+k+'.json'))
Path('adoption.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
for k,v in m['flows'].items():
 capability,gaps=notes[k]
 Path('docs/'+k+'.md').write_text(f"""# {k} · {v['anomaly']}

Use this reference in an existing ticket. Supply its canonical repository, issue URL and immutable node ID separately. Missing identity means HOLD.

- Manifest adoption.json 0.4 SHA-256 {pin('adoption.json')}
- Flow {v['urn']} at {v['locator']} SHA-256 {v['sha256']}
- Projection {m['registry']} SHA-256 {pin('projection/assets.json')}
- URI contract {m['io']} export SHA-256 {v['contract_export']}
- Verification URI {m['procedure']}
- Capability · {capability}
- Evidence request · {v['request']}

## Gaps

{gaps}

Record exact input and report hashes, revision, UTC observation cutoff and correlation outside ticket prose. Apply the [local budget and native gates](adoption.md). Production HOLD. No ticket text enters an executor.
""")
