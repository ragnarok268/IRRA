import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from test_core import event
from irra import analyze
class Evaluation(unittest.TestCase):
    def test_synthetic_benchmark(self):
        script = Path(__file__).resolve().parents[1] / 'benchmarks' / 'run.py'
        result = json.loads(subprocess.check_output([sys.executable, str(script), '10']))
        self.assertEqual(result['expected_candidates'], 5)
        self.assertEqual(result['actual_candidates'], 5)
        self.assertEqual(result['correct'], 10)

    def invoke(self, rows, *args):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input'; q=Path(d)/'output'
            p.write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
            before=p.read_bytes()
            r=subprocess.run([sys.executable,'-m','irra',str(p),str(q),*args],capture_output=True)
            self.assertEqual(before,p.read_bytes())
            return r.returncode, json.loads(q.read_text()) if q.exists() else None
    def test_case_limit(self):
        for mode in ('direct','disk','ordered'):
            self.assertEqual(self.invoke([event(i,id=f'{i:05}') for i in range(2001)],'--mode',mode),(2,None))
    def test_unknown_and_boolean(self):
        for r in (event(0,extra={'a':1}),event(0,evidence_validated='true')):
            self.assertEqual(self.invoke([r]),(2,None))
    def test_coverage_default(self):
        code,r=self.invoke([event(0),event(1)])
        self.assertEqual(code,0); self.assertNotIn('potentially_redundant',r['totals'])
    def test_cross_case(self):
        self.assertNotIn('potentially_redundant',analyze([event(0),event(1,case='other')],coverage_complete=True)['totals'])
    def test_late_state(self):
        for mode in ('direct','disk','ordered'):
            code,r=self.invoke([event(0),event(1),event(2,type='change',state='new')],'--coverage-complete','--mode',mode)
            self.assertEqual(code,0); self.assertNotIn('potentially_redundant',r['totals'])
    def test_output_exists(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input'; p.write_text(json.dumps(event(0))+'\n'); q=Path(d)/'output'; q.write_text('preserve')
            r=subprocess.run([sys.executable,'-m','irra',str(p),str(q)],capture_output=True)
            self.assertEqual(r.returncode,2); self.assertEqual(q.read_text(),'preserve')
