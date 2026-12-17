"""Independent conservative candidate audit; attestations are not proof."""
from datetime import datetime
from collections import defaultdict

def audit(records, findings, coverage):
    index = {(r['tenant'],r['case'],r['id']):r for r in records}
    scopes=defaultdict(list)
    for key,r in index.items(): scopes[key[:2]+(r.get('scope'),)].append(r)
    unsafe_cases={k[:2] for k,r in index.items() if not r.get('scope')}
    def time(r,k): return datetime.fromisoformat(r[k].replace('Z','+00:00'))
    def eligible(r):
        return (all(r.get(k) for k in ('type','scope','input','snapshot','state','source','evidence','start','end','valid_until'))
                and r.get('outcome')=='success' and r.get('verification')=='verified'
                and r.get('mandatory') is False and r.get('independent') is False
                and r.get('kind')=='analysis' and r.get('evidence_validated') is True
                and r.get('dependencies')==[] and 'retry' in r and r['retry'] is None
                and time(r,'start')<=time(r,'end')<=time(r,'valid_until'))
    # Precompute scope constraints once, not per candidate.
    blocked=set()
    for key,rows in scopes.items():
        if len({r.get('state') for r in rows})!=1 or any(not r.get('state') or not r.get('start') or not r.get('end') or time(r,'start')>time(r,'end') for r in rows): blocked.add(key)
    rejected=[]
    for f in findings:
        if f['classification']!='potentially_redundant': continue
        k=tuple(f['record']); p=tuple(f.get('reference') or ()); a=index.get(k); b=index.get(p)
        ok=bool(coverage is True and a and b and k!=p and k[:2]==p[:2] and k[:2] not in unsafe_cases and k[:2]+(a.get('scope'),) not in blocked and eligible(a) and eligible(b))
        if ok:
            ok=all(a[x]==b[x] for x in ('type','scope','input','snapshot','state','evidence')) and time(b,'end')<=time(a,'start') and time(b,'valid_until')>=time(a,'end')
        if not ok: rejected.append(k)
    return rejected
