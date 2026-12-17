import unittest
from router import solve
from benchmark import run
class Tests(unittest.TestCase):
    def test_simple(self): self.assertEqual(solve('2+3*4').answer,'14')
    def test_fraction(self): self.assertEqual(solve('1/3').answer,'1/3')
    def test_large(self): self.assertEqual(solve('10000000000000000+1').answer,'10000000000000001')
    def test_reject(self):
        with self.assertRaises(ValueError): solve('__import__("os")')
    def test_benchmark(self): self.assertEqual(run()['results']['adaptive']['accuracy'],1)
