"""Bounded case distribution; never infer completeness from input ordering."""
from collections import Counter
from itertools import groupby
import json, sqlite3, tempfile
from pathlib import Path
from .core import analyze, validate, VERSION
from .observability import summarize

MAX_CASE=100000
MAX_EVENTS=1000000

def key(r):
    validate(r)
    return r['tenant'],r['case'],r['id']

def ordered(records):
    previous=None
    for r in records:
        k=key(r)
        if previous is not None and k<=previous:
            raise ValueError('ordered mode requires strictly increasing tenant/case/id')
        previous=k
        yield r

def distributed(records):
    with tempfile.TemporaryDirectory(prefix='irra-') as d:
        with sqlite3.connect(Path(d)/'events.sqlite') as db:
            db.execute('PRAGMA cache_size=-2048')
            db.execute('CREATE TABLE events (tenant TEXT, incident TEXT, id TEXT, payload TEXT, PRIMARY KEY(tenant,incident,id)) WITHOUT ROWID')
            for i,r in enumerate(records):
                if i>=MAX_EVENTS: raise ValueError('event limit')
                try: db.execute('INSERT INTO events VALUES (?,?,?,?)',(*key(r),json.dumps(r,ensure_ascii=True,allow_nan=False)))
                except sqlite3.IntegrityError as exc: raise ValueError('duplicate identifier') from exc
            for payload, in db.execute('SELECT payload FROM events ORDER BY tenant,incident,id'):
                yield json.loads(payload)

def scan(records, *, coverage_complete=False, mode='disk', emit=None, limit=20):
    """Compact summary; emit is provisional until successful return. No cross-case inference."""
    if mode not in ('disk','ordered') or type(coverage_complete) is not bool: raise ValueError('mode or coverage')
    totals=Counter(); groups={}; n=0; registry={}; invalidated=False
    source=distributed(records) if mode=='disk' else ordered(records)
    try:
        for _,rows in groupby(source,lambda r:(r['tenant'],r['case'])):
            batch=[]
            for r in rows:
                n+=1
                if n>MAX_EVENTS or len(batch)>=MAX_CASE: raise ValueError('event or case limit')
                batch.append(r)
            result=analyze(batch,coverage_complete=coverage_complete)
            totals.update(result['totals'])
            for name,spec in result['capabilities']['registry'].items():
                if name not in registry: registry[name]={**spec,'eligible_records':0,'missing':Counter()}
                entry=registry[name]; entry['eligible_records']+=spec['eligible_records']; entry['missing'].update(spec['missing'])
                if name=='redundancy' and spec['state']=='invalidated': invalidated=True
            for f in result['findings']:
                if emit is not None: emit(f)
                if f['classification']=='potentially_redundant':
                    k=(f['record'][0],f['pattern_type'],tuple(f['reasons']))
                    if k not in groups:
                        if len(groups)>=100000: raise ValueError('pattern limit')
                        groups[k]=[0,[]]
                    g=groups[k]; g[0]+=1
                    if len(g[1])<3:g[1].append(f['record'])
            del result,batch
    finally: source.close()
    if not n: registry=summarize([],coverage_complete)["registry"]
    for name,spec in registry.items():
        count=spec['eligible_records']; spec['missing']=dict(sorted(spec['missing'].items()))
        spec['state']='available' if n and count==n else 'partially available' if count else 'unavailable'
        if name=='labor' or (name=='redundancy' and not coverage_complete):spec['state']='restricted'
        if name=='redundancy' and coverage_complete and invalidated:spec['state']='invalidated'
    ranked=sorted(groups.items(),key=lambda kv:(-kv[1][0],kv[0]))
    return dict(engine=VERSION,records=n,totals=dict(totals),labor={'confirmed_seconds':0,'potential_seconds':None,'reason':'Concurrency and active interval attribution not established; no savings inferred.'},group_count=len(groups),shown_groups=[dict(tenant=k[0],pattern=k[1],reason_codes=list(k[2]),count=v[0],sample_records=v[1],interpretation='matching recorded conditions; root cause unverified') for k,v in ranked[:limit]],omitted_groups=max(0,len(groups)-limit),limitations='Caller attestations are not independently authenticated. Direct-mode JSON retains individual references; compact output contains samples only. No authorization to omit checks.',registry=registry)
