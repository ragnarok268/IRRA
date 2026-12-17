import json,time,resource,sys
from irra import analyze
from irra.__main__ import render
n=int(sys.argv[1]); level=int(sys.argv[2]); t=time.perf_counter()
def rows():
 for i in range(n):
  r=dict(version=1,tenant='t',case=str(i//2),id=str(i),type='query',outcome='success',start=f'2026-01-01T00:0{2*(i%2)}:00Z',end=f'2026-01-01T00:0{2*(i%2)+1}:00Z')
  if level>=2:r.update(scope='host',input='i',actor='a',retry=None)
  if level>=3:r.update(snapshot='s',state='1',valid_until='2026-01-02T00:00:00Z',source='synthetic',evidence=['e'],verification='verified',independent=False,mandatory=False,kind='analysis',dependencies=[],evidence_validated=True)
  yield r
r=analyze(rows(),coverage_complete=level>=3); elapsed=time.perf_counter()-t;t=time.perf_counter(); h=render(r); print(json.dumps(dict(n=n,level=level,seconds=elapsed,html_seconds=time.perf_counter()-t,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,totals=r['totals'],html_bytes=len(h))))
