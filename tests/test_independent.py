import unittest, random
from test_core import event
from irra import analyze
from irra.verifier import audit
from irra.consolidation import consolidate
from irra.__main__ import render
class Independent(unittest.TestCase):
    def test_empty_retry(self):
        rows=[event(0),event(1,retry='')]
        self.assertNotIn('potentially_redundant',analyze(rows,coverage_complete=True)['totals'])
    def test_forged_reference(self):
        rows=[event(0),event(1,tenant='other')]
        f={'record':['other','c','1'],'reference':['t','c','0'],'classification':'potentially_redundant'}
        self.assertEqual(audit(rows,[f],True),[('other','c','1')])
    def test_holdout(self):
        # Labels defined before analysis; separate cases simulate analyst handoffs.
        rows=[]; expected=set()
        for i in range(60):
            case=str(i); a=event(0,case=case,actor='shift-a'); b=event(1,case=case,actor='shift-b')
            mode=i%6
            if mode==0: expected.add(('t',case,'1'))
            elif mode==1: b['independent']=True
            elif mode==2: b['state']='2'
            elif mode==3: b['evidence_validated']=False
            elif mode==4: b['mandatory']=True
            else: b['scope']='other'
            rows.extend([a,b])
        random.Random(43).shuffle(rows)
        r=analyze(rows,coverage_complete=True)
        self.assertEqual({tuple(f['record']) for f in r['findings'] if f['classification']=='potentially_redundant'},expected)
        self.assertEqual(sum(g['count'] for g in consolidate(r)),len(expected))
        self.assertEqual(len(consolidate(r)),1)
        self.assertLess(len(render(r)),len(render(r,full=True)))
