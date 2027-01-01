from delivery import *
from io import StringIO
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


class Qualification(unittest.TestCase):
    clean = ('a' * 40, 'clean')

    def observe(self, action=lambda: None, before=clean, after=clean):
        suite = unittest.TestSuite([unittest.FunctionTestCase(action)])
        with patch('delivery.compose_inputs'), patch('sys.stderr', new=StringIO()), \
                patch('delivery.source_snapshot', side_effect=[before, after]), \
                patch.object(unittest.defaultTestLoader, 'loadTestsFromNames', return_value=suite):
            return qualify('replay', [])

    def test_receipt_binds_actual_counts_without_granting_acceptance(self):
        code, run = self.observe()
        self.assertEqual((code, run['outcome'], run['counts']['run']), (0, 'PASS', 1))
        self.assertEqual(run['commit'], self.clean[0])
        self.assertEqual(run['python'], sys.version.split()[0])
        self.assertEqual(run['inputs_sha256'], {'checksums': sha(Path('SHA256SUMS').read_bytes())})
        with TemporaryDirectory() as folder:
            result = deliver([], Path(folder), 'replay', code, test_run=run)
            with zipfile.ZipFile(result['return_zip']) as z:
                body = z.read('receipt.json')
                self.assertNotIn(folder.encode(), body)
                self.assertNotIn(str(Path.cwd()).encode(), body)
                receipt = json.loads(body)
                self.assertEqual(receipt['test_run'], run)
                self.assertLessEqual(instant(receipt['started_at']), instant(receipt['ended_at']))
                self.assertEqual(receipt['exit_code'], code)
                self.assertEqual(receipt['production'], 'HOLD')
                self.assertFalse(receipt['authority'] or receipt['acceptance'])
                self.assertIn(sha(body).encode(), z.read('SHA256SUMS'))

    def test_missing_dirty_or_moving_source_cannot_pass(self):
        for snapshot in ((None, 'unknown'), ('a' * 40, 'modified'), ('b' * 40, 'clean')):
            with self.subTest(snapshot=snapshot):
                self.assertEqual(self.observe(after=snapshot)[1]['outcome'], 'UNBOUND')
        for snapshot in ((None, 'unknown'), ('a' * 40, 'modified')):
            self.assertEqual(self.observe(before=snapshot, after=snapshot)[1]['outcome'], 'UNBOUND')
        with patch('delivery.subprocess.check_output', side_effect=FileNotFoundError):
            self.assertEqual(source_snapshot(), (None, 'unknown'))

    def test_failed_skipped_and_interrupted_suites(self):
        for error, field, expected, code in (
            (AssertionError(), 'failures', 'FAILED', 1),
            (RuntimeError(), 'errors', 'FAILED', 1),
            (unittest.SkipTest('unavailable'), 'skipped', 'INCOMPLETE', 0),
            (KeyboardInterrupt(), None, 'INTERRUPTED', 130),
        ):
            def stop():
                raise error
            with self.subTest(outcome=expected):
                actual, run = self.observe(stop)
                self.assertEqual((actual, run['outcome']), (code, expected))
                if field:
                    self.assertEqual(run['counts'][field], 1)
                else:
                    self.assertIsNone(run['counts'])

    def test_failed_composition_preserves_exit_and_does_not_claim_tests(self):
        with patch('delivery.compose_inputs', side_effect=subprocess.CalledProcessError(4, 'compose')):
            code, run = qualify('replay', [])
        self.assertEqual((code, run['counts'], run['outcome']), (4, None, 'FAILED'))

    def test_digest_drift_and_archive_privacy(self):
        with TemporaryDirectory() as folder:
            archive = Path(folder) / 'private.zip'
            archive.write_bytes(b'local input')
            pins = input_digests(['--archive', str(archive)])
            self.assertEqual(pins['archive'], sha(archive.read_bytes()))
            self.assertNotIn(folder, json.dumps(pins))
        with patch('delivery.input_digests', side_effect=[pins, {'checksums': 'f' * 64}]):
            self.assertEqual(self.observe()[1]['outcome'], 'UNBOUND')
