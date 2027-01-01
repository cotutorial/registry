import unittest,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
r=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover(str(pathlib.Path(__file__).resolve().parent),pattern='test_reconcile.py'))
if r.wasSuccessful():print('ATLAS_PROBE_FINISHED ticket-reconciliation')
raise SystemExit(0 if r.wasSuccessful() else 1)
