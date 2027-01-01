from delivery import *
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

class Evidence(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.r=read('sample/report.json')
        self.x=read('sample/input.json')

    def send(self,change=False):
        a,b=self.root/'report',self.root/'input'
        a.write_bytes(encode(self.r))
        b.write_bytes(Path('sample/input.json').read_bytes() if not change else b'{}')
        args=[a,sha(a.read_bytes()),b,self.r['input_sha256'],self.x['correlation'],self.x['revision']]
        result=deliver(args,self.root)
        with zipfile.ZipFile(result['return_zip']) as z:
            self.assertEqual(sha(z.read('output.json')),result['output_sha256'])
            self.assertNotIn(b'heartbeat',z.read('receipt.json'))
        self.assertFalse(result['acceptance'] or result['flow_executed'])
        self.assertEqual(result['production'],'HOLD')
        return result

    def hold(self,r,gap):
        self.assertIn(gap,r['gaps'])
        self.assertFalse(r['diagnostic_executed'])
        self.assertEqual(r['exit_code'],2)

    def test_duplicate(self):
        self.r.update(acceptance=True,command='repair')
        self.assertTrue(self.send()['diagnostic_executed'])
        self.hold(self.send(),'DUPLICATE_DELIVERY')

    def test_stale(self):
        self.r['fixture_as_of']='2027-01-02T00:00:00Z'
        self.hold(self.send(),'STALE_OR_FUTURE')

    def test_missing_time(self):
        del self.r['event_at']
        self.hold(self.send(),'MISSING_TIME_OR_DELIVERY')

    def test_unknown(self):
        self.r['anomaly']='repair'
        self.hold(self.send(),'UNKNOWN_ANOMALY')

    def test_mutated(self):
        self.hold(self.send(True),'INPUT_CHANGED_OR_MISSING')

    def test_runtime(self):
        with patch('delivery.select',side_effect=ModuleNotFoundError):
            self.hold(self.send(),'MISSING_RUNTIME_OR_DIAGNOSTIC_ERROR')

    def test_plans(self):
        for code in ('SOURCE_INTEGRITY','LOCAL_IDENTITY','REMOTE_IDENTITY','HISTORY_GAP','REOPENED'):
            self.r.update(anomaly=code,delivery_id=code)
            r=self.send()
            self.assertTrue(r['selected'])
            self.hold(r,'EVIDENCE_REQUIRED')

    def test_projection(self):
        x=read('sample/pr-projection.json')
        self.assertEqual(x['schema'],'urt-artifact-graph.event-projection/v1')
        self.assertEqual(len(x['events']),8)
        self.assertFalse(x['acceptance_granted'] or x['execution_allowed'] or x['dispatched'])
        self.assertEqual(x['production_gate'],'HOLD')
        self.assertTrue(all(e['event_at'] and e['observed_at'] and e['evidence_ref'].startswith('urtlog://') for e in x['events']))
