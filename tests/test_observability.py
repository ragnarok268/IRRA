import unittest,random,copy
from test_core import event
from irra import analyze
class Observability(unittest.TestCase):
    def test_missing_fields(self):
        fields='type scope input snapshot state start end valid_until source evidence verification independent mandatory kind dependencies retry outcome evidence_validated'.split()
        for field in fields:
            for pos in (0,1):
                rows=[event(0),event(1)]; del rows[pos][field]
                self.assertNotIn('potentially_redundant',analyze(rows,coverage_complete=True)['totals'],field)
    def test_coverage(self):
        self.assertNotIn('potentially_redundant',analyze([event(0),event(1)])['totals'])
    def test_transition(self):
        rows=[event(0),event(1,id='transition',type='contain',state='2',start='2026-01-01T00:01:10Z',end='2026-01-01T00:01:20Z'),event(2)]
        self.assertNotIn('potentially_redundant',analyze(rows,coverage_complete=True)['totals'])
    def test_order(self):
        rows=[event(0),event(1),event(2,tenant='other')]; expected=analyze(rows,coverage_complete=True)
        for i in range(20):
            random.Random(i).shuffle(rows); self.assertEqual(expected,analyze(rows,coverage_complete=True))
    def test_basic(self):
        rows=[dict(version=1,tenant='t',case='c',id=str(i),type='query') for i in range(5)]
        r=analyze(rows); self.assertEqual(r['capabilities']['frequency'][0]['count'],5); self.assertEqual(r['capabilities']['registry']['frequency']['state'],'available')
