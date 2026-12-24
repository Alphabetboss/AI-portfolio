import unittest
import tempfile
from unittest.mock import patch
import evaluate as e

class Tests(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(len(set(c['category'] for c in e.cases)),10)
        for c in e.cases:
            a,b = [e.messages(c,v) for v in (False,True)]
            self.assertEqual(a[1:],b[1:])
            self.assertNotEqual(a[0],b[0])
            self.assertEqual(a[-1]['role'],'user')
            self.assertTrue(all(c.values()))

    def test_score(self):
        self.assertTrue(e.score(' 4\n','4'))
        self.assertFalse(e.score('4 psi','4'))

    def test_report(self):
        with tempfile.TemporaryDirectory() as d, patch.object(e,'ROOT',e.Path(d)):
            replies = iter([v for i,c in enumerate(e.cases) for v in
                            ('=bad' if i%2 else c['expected'], c['expected'] if i%2 else 'wrong')])
            p = e.run('fixture',lambda *_: next(replies))
            data = (p/'results.csv').read_text()
            self.assertEqual(data.count('regressed'),5)
            self.assertEqual(data.count('improved'),5)
            self.assertIn("'=bad",data)
