import sys,time,json,resource,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1])); sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from test_core import event
from irra import analyze
from irra.__main__ import render
n=int(sys.argv[1]); data=[event(i%2,case=str(i//2)) for i in range(n)]
t=time.perf_counter(); result=analyze(data,coverage_complete=True); elapsed=time.perf_counter()-t
t=time.perf_counter(); html=render(result); rt=time.perf_counter()-t
expected=n//2; actual=result['totals'].get('potentially_redundant',0)
correct=sum(f['classification']==('potentially_redundant' if f['record'][2]=='1' else 'insufficient_information') for f in result['findings'])
print(json.dumps(dict(events=n,seconds=elapsed,throughput=n/elapsed,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,report_seconds=rt,expected_candidates=expected,actual_candidates=actual,correct=correct,environment=platform.platform(),python=platform.python_version())))
