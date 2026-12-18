import unittest,tempfile
from pathlib import Path
from learned import Policy,LearnedRouter
from engine import Mock
class LearnedTests(unittest.TestCase):
    def test_fit(self):
        p=Policy().fit([('1 + 2',1),('1 * 2',0)]*20); self.assertGreater(p.probability('1 + 2'),.8); self.assertLess(p.probability('1 * 2'),.2)
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'p.json'; p=Policy(); p.save(f); self.assertEqual(p.weights,Policy.load(f).weights)
    def test_escalation(self):
        r=LearnedRouter(Mock(),Policy(),0).run('2 * 3'); self.assertTrue(r['verified']); self.assertEqual(len(r['calls']),2)
    def test_direct(self):
        r=LearnedRouter(Mock(),Policy(),1).run('2 * 3'); self.assertTrue(r['verified']); self.assertEqual(len(r['calls']),1)
