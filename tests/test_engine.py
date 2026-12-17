import unittest
from engine import Router,Mock,verify,complex_task,Reply
class Tests(unittest.TestCase):
    def test_exact(self): self.assertTrue(verify('2 / 3','2/3'))
    def test_wrong(self): self.assertFalse(verify('2 + 3','6'))
    def test_unknown(self): self.assertIsNone(verify('Explain gravity','anything'))
    def test_complex(self): self.assertTrue(complex_task('2 * 3'))
    def test_adaptive(self): self.assertTrue(Router(Mock()).run('2 * 3')['verified'])
    def test_easy(self): self.assertEqual(len(Router(Mock()).run('2 + 3')['calls']),1)
    def test_baseline(self): self.assertFalse(Router(Mock()).run('2 * 3','small')['verified'])
