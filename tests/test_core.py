import unittest,copy
from irra import analyze
from irra.__main__ import render

def event(i,**kw):
    r=dict(version=1,tenant='t',case='c',id=str(i),type='query',scope='host',input='i',snapshot='s',state='1',start='2026-01-01T00:00:00Z',end='2026-01-01T00:01:00Z',valid_until='2026-01-02T00:00:00Z',outcome='success',verification='verified',independent=False,mandatory=False,kind='analysis',evidence=['e'],source='synthetic',dependencies=[],retry=None,evidence_validated=True)
    if i: r.update(start='2026-01-01T00:02:00Z',end='2026-01-01T00:03:00Z')
    r.update(kw); return r
class Tests(unittest.TestCase):
    def test_cases(self):
        for changes,expected in [({},'potentially_redundant'),({'mandatory':True},'necessary_repetition'),({'independent':True},'independent_verification'),({'state':'2'},'changed_state_investigation'),({'scope':'other'},'different_scope_investigation'),({'tenant':'other'},'insufficient_information'),({'evidence':[]},'insufficient_information'),({'dependencies':['missing']},'insufficient_information'),({'kind':'remediation'},'insufficient_information'),({'start':'2026-01-01T00:00:30Z'},'insufficient_information'),({'outcome':'failure'},'conflicting_evidence')]:
            with self.subTest(changes=changes):
                r=analyze([event(0),event(1,**changes)],coverage_complete=True); self.assertEqual(next(f for f in r['findings'] if f['record'][2]=='1')['classification'],expected)
    def test_determinism(self):
        a=[event(0),event(1)]; b=copy.deepcopy(a); self.assertEqual(analyze(a),analyze(reversed(a))); self.assertEqual(a,b)
    def test_duplicate(self):
        with self.assertRaises(ValueError): analyze([event(0),event(0)])
    def test_invalid(self):
        for changes in [{'version':2},{'start':'bad'},{'mandatory':'false'},{'tenant':None}]:
            with self.assertRaises(ValueError): analyze([event(0,**changes)])
    def test_html(self):
        self.assertNotIn('<script>',render(analyze([event(0,id='<script>')])))
    def test_retry(self):
        a=event(0,outcome='failure'); b=event(1,retry='0',snapshot='new'); self.assertEqual(analyze([a,b])['findings'][1]['classification'],'necessary_retry')
