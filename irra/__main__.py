import argparse,json,html,sys,os,tempfile,sqlite3
from contextlib import nullcontext
from pathlib import Path
from .core import analyze

def pairs(items):
    d={}
    for k,v in items:
        if k in d: raise ValueError('duplicate JSON key')
        d[k]=v
    return d

MAX_CASE_EVENTS = 2000
MAX_CASE_BYTES = 4 * 1024 * 1024
MAX_INPUT_BYTES = 64 * 1024 * 1024
MAX_INPUT_EVENTS = 100000

def read(path):
    with (nullcontext(sys.stdin.buffer) if str(path)=='-' else open(path,'rb')) as f:
        total=0; counts={}; sizes={}; n=0
        while True:
            line=f.readline(65537)
            if not line: break
            total+=len(line)
            if len(line)>65536 or total>MAX_INPUT_BYTES: raise ValueError('input limit')
            r=json.loads(line.decode('utf-8'),object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')))
            from .core import validate, MATCH, KEYS
            validate(r)
            allowed=set(KEYS+MATCH+('version','actor','outcome','verification','retry','kind','source','dependencies','evidence','independent','mandatory','evidence_validated','start','end','valid_until','active_seconds'))
            if set(r)-allowed: raise ValueError('unknown field')
            k=(r['tenant'],r['case']); n+=1
            counts[k]=counts.get(k,0)+1; sizes[k]=sizes.get(k,0)+len(line)
            if n>MAX_INPUT_EVENTS or counts[k]>MAX_CASE_EVENTS or sizes[k]>MAX_CASE_BYTES: raise ValueError('evaluation envelope exceeded')
            yield r

def render(result, *, full=False):
    from .consolidation import summary
    if not full: result=summary(result)
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'"><title>IRRA findings</title><h1>IRRA diagnostic findings</h1><p>Review candidates only. No security checks may be removed on this basis.</p><pre>'+html.escape(json.dumps(result,indent=2,ensure_ascii=True))+'</pre></html>'

def main():
    p=argparse.ArgumentParser(); p.add_argument('input'); p.add_argument('output'); p.add_argument('--mode',choices=['direct','disk','ordered'],default='disk'); p.add_argument('--html',action='store_true'); p.add_argument('--full',action='store_true'); p.add_argument('--coverage-complete',action='store_true'); a=p.parse_args()
    try:
        source=Path(a.input); target=Path(a.output)
        if (a.input!='-' and not source.is_file()) or (a.output!='-' and (target.exists() or target.is_symlink())): raise ValueError('regular input and new output required')
        if a.full or a.mode=='direct':
            result=analyze(read(source),coverage_complete=a.coverage_complete)
            payload=render(result,full=a.full) if a.html else json.dumps(result,sort_keys=True,indent=2)
        else:
            from .stream import scan
            result=scan(read(source),coverage_complete=a.coverage_complete,mode=a.mode)
            payload=render(result,full=True) if a.html else json.dumps(result,sort_keys=True,indent=2)
        # Exclusive creation; never overwrite existing evidence or output.
        if a.output=='-': print(payload)
        else:
            fd,tmp=tempfile.mkstemp(dir=target.parent)
            try:
                with os.fdopen(fd,'w',encoding='utf-8',newline='\n') as f: f.write(payload+'\n'); f.flush(); os.fsync(f.fileno())
                os.link(tmp,target)
            finally: os.unlink(tmp)
        print(json.dumps(result['totals'],sort_keys=True),file=sys.stderr); return 0
    except (OSError,ValueError,RecursionError,UnicodeError,sqlite3.Error,OverflowError,MemoryError):
        print('IRRA restricted: invalid input or unavailable output; no conclusions issued.',file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
