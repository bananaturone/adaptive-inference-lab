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
    def test_escalation(self): self.assertEqual(len(Router(Mock()).run('2 * 3')['calls']),2)
    def test_disagreement(self):
        class P:
            def ask(self,m,q): return Reply(m,m,0,0,None)
        self.assertEqual(Router(P()).run('Explain gravity')['answer'],'strong')
    def test_agreement(self):
        class P:
            def ask(self,m,q): return Reply('same',m,0,0,None)
        r=Router(P()).run('Explain gravity'); self.assertIsNone(r['verified']); self.assertEqual(len(r['calls']),2)
