import unittest,random
from test_core import event
from irra import analyze
from irra.stream import scan
from irra.consolidation import summary
class Stream(unittest.TestCase):
    def test_equivalence(self):
        rows=[event(i,case=str(c),tenant=t,**({'mandatory':True} if c%3==0 and i else {})) for t in ('a','b') for c in range(20) for i in range(2)]
        expected=analyze(rows,coverage_complete=True)
        for mode in ('disk','ordered'):
            data=sorted(rows,key=lambda r:(r['tenant'],r['case'],r['id']))
            if mode=='disk':random.Random(8).shuffle(data)
            findings=[]; actual=scan(data,mode=mode,coverage_complete=True,emit=findings.append)
            self.assertEqual(findings,expected['findings'])
            self.assertEqual(actual['registry'],expected['capabilities']['registry'])
            self.assertEqual({k:v for k,v in actual.items() if k!='registry'},summary(expected))
    def test_reject(self):
        for mode in ('disk','ordered'):
            with self.assertRaises(ValueError):scan([event(0),event(0)],mode=mode)
        with self.assertRaises(ValueError):scan([event(1),event(0)],mode='ordered')
    def test_state(self):
        rows=[event(0),event(1),event(2,type='contain',state='2')]
        self.assertNotIn('potentially_redundant',scan(rows,coverage_complete=True)['totals'])
