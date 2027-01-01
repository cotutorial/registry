import unittest, tempfile, copy
from compose import *
from choose import select

class Tests(unittest.TestCase):
    def setUp(self):
        self.index=catalog()
        self.f=read('flows/inventory.json')
        self.nodes=self.f['nodes']
    def invalid(self):
        with self.assertRaises(ValueError):
            plan(self.f,self.index)
    def test_graph(self):
        a=plan(self.f,self.index)
        self.nodes.reverse()
        self.assertEqual(a,plan(self.f,self.index))
        self.assertEqual(a[:3],plan(read('flows/metrics.json'),self.index)[:3])
    def test_cycle(self):
        self.nodes[0]['depends_on']=[self.nodes[-1]['ref']]
        self.invalid()
    def test_foreign(self):
        self.nodes[-1]['ref']='urn:foreign:abc'
        self.invalid()
    def test_duplicate(self):
        self.nodes.append(self.nodes[0])
        self.invalid()
    def test_missing(self):
        self.nodes.pop(0)
        self.invalid()
    def test_alias(self):
        self.nodes[0]['pin']='latest'
        self.invalid()
    def test_conflict(self):
        self.index[self.nodes[0]['ref']]['observed_at']='later'
        self.invalid()
    def test_urn(self):
        n=self.nodes[1]
        a=self.index[n['ref']]
        for key in ('inputs_urn','outputs_urn'):
            for value in ('','urn:foreign:abc'):
                old=a[key]
                a[key]=value
                n['pin']=a['revision']=revision(a)
                self.invalid()
                a[key]=old
    def test_metadata(self):
        for p in Path('fixtures').glob('*.json'):
            d=read(p)
            self.assertFalse(d['export']['executed_on_export'])
            for s in d['adapter']['tutorial']['steps']:
                self.assertEqual(s['actions'],[])
                self.assertNotIn('command',s)
    def test_select(self):
        with tempfile.TemporaryDirectory() as root:
            a,b=Path(root)/'a',Path(root)/'b'
            rev='a'*40
            ctx=dict(revision=rev,correlation='abc')
            for code in ('QUEUE_ALERT','PR_GAP','READBACK_GAP','RECEIPT_GAP','unknown'):
                x=dict(ctx,schema='atlas.metrics-input/v1',source='FIXTURE',
                       runs=[dict(heartbeat=1,hard=1,held=0,transient=0)])
                if code=='PR_GAP':
                    x.update(schema='atlas.pr-evidence/v1',subject=dict(base=rev,head=rev,tested_tree=rev,repo='org/repo',ticket='T',pr=1,correlation_id='abc'))
                b.write_text(json.dumps(x))
                digest=sha(b.read_bytes())
                a.write_text(json.dumps(dict(ctx,schema='cotutorial.anomaly/v1',anomaly=code,input_sha256=digest,advice='run command')))
                args=[a,sha(a.read_bytes()),b,digest,'abc',rev]
                result=select(*args)
                self.assertEqual(result['executed'],code in ('QUEUE_ALERT','PR_GAP'))
                self.assertEqual(result['production'],'HOLD')
                self.assertEqual('urn' in result,code!='unknown')
                for i in [1,2,3,4,5]:
                    bad=args.copy()
                    bad[i]='missing'
                    self.assertEqual(select(*bad)['status'],'HOLD')
    def test_adoption(self):
        m=read('adoption.json')
        for path,pin in m['files'].items():
            self.assertEqual(pin,sha(Path(path).read_bytes()))
        self.assertEqual(len(m['flows']),len(read('routes.json')))
        for k,f in m['flows'].items():
            self.assertEqual(f['sha256'],sha(Path(f['locator']).read_bytes()))
            self.assertEqual(f['urn'],read('routes.json')[f['anomaly']]['urn'])
            fixture=Path('fixtures',k+'.json')
            self.assertEqual(f['fixture_sha256'],sha(fixture.read_bytes()))
            self.assertEqual(f['contract_export'],read(fixture)['export']['export_sha256'])
            self.assertIn(sha(Path('adoption.json').read_bytes()),Path('docs',k+'.md').read_text())
