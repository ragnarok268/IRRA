import sys,time,json,resource,hashlib
from irra import analyze
from irra.stream import scan
from irra.consolidation import summary
n=int(sys.argv[1]); mode=sys.argv[2]
def rows():
 for i in range(n):
  yield dict(version=1,tenant='t',case=f'{i//2:09}',id=str(i%2),type='query',outcome='success',start=f'2026-01-01T00:0{2*(i%2)}:00Z',end=f'2026-01-01T00:0{2*(i%2)+1}:00Z',scope='host',input='i',actor='a',retry=None,snapshot='s',state='1',valid_until='2026-01-02T00:00:00Z',source='synthetic',evidence=['e'],verification='verified',independent=False,mandatory=False,kind='analysis',dependencies=[],evidence_validated=True)
h=hashlib.sha256()
def emit(f):h.update(json.dumps(f,sort_keys=True).encode()+b'\n')
t=time.perf_counter()
if mode=='direct':
 r=analyze(rows(),coverage_complete=True)
 for f in r['findings']:emit(f)
 s=summary(r)
else:s=scan(rows(),coverage_complete=True,mode=mode,emit=emit)
print(json.dumps(dict(n=n,mode=mode,seconds=time.perf_counter()-t,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,digest=h.hexdigest(),totals=s['totals'])))
