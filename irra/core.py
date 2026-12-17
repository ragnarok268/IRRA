"""Offline conservative reconciliation. No I/O."""
from collections import Counter, defaultdict
from datetime import datetime
import hashlib, json
VERSION='0.5.0'
KEYS=('tenant','case','id')
MATCH=('type','scope','input','snapshot','state')
def stamp(s):
    if not isinstance(s,str): raise ValueError('timestamp')
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone required')
    return d

def validate(r):
    if not isinstance(r,dict) or type(r.get('version')) is not int or r['version']!=1: raise ValueError('schema version')
    for k in KEYS:
        if not isinstance(r.get(k),str) or not r[k] or len(r[k])>256: raise ValueError('identifier')
    for k in MATCH+('actor','outcome','verification','retry','kind','source'):
        if r.get(k) is not None and (not isinstance(r[k],str) or len(r[k])>1024): raise ValueError('field type')
    for k in ('dependencies','evidence'):
        v=r.get(k,[])
        if not isinstance(v,list) or len(v)>128 or any(not isinstance(x,str) or not x or len(x)>256 for x in v): raise ValueError('references')
    for k in ('independent','mandatory','evidence_validated'):
        if r.get(k) is not None and type(r[k]) is not bool: raise ValueError('boolean')
    for k in ('start','end','valid_until'):
        if r.get(k) is not None: stamp(r[k])
    if r.get('active_seconds') is not None and (type(r['active_seconds']) is not int or not 0<=r['active_seconds']<=86400): raise ValueError('duration')
    return r

def analyze(records, *, coverage_complete=False):
    from .observability import summarize, candidate_gate
    if type(coverage_complete) is not bool: raise ValueError("coverage flag")
    index={}; times={}; groups=defaultdict(list); findings=[]
    for r in records:
        validate(r); key=tuple(r[k] for k in KEYS)
        if key in index: raise ValueError('duplicate identifier')
        if len(index)>=100000: raise ValueError('event limit')
        index[key]=r; times[key]=tuple(stamp(r[k]) if r.get(k) else None for k in ('start','end','valid_until'))
    def issues(key,r):
        s,e,v=times[key]; out=[]
        if s and e and e<s: out.append('INVALID_CHRONOLOGY')
        if r.get('outcome')=='success' and not r.get('evidence'): out.append('UNSUPPORTED_COMPLETION')
        if r.get('kind')=='remediation' and r.get('verification')!='verified': out.append('REMEDIATION_UNVERIFIED')
        if e and v and v<e: out.append('EXPIRED_EVIDENCE')
        for d in r.get('dependencies',[]):
            dk=key[:2]+(d,); dep=index.get(dk)
            if not dep: out.append('MISSING_DEPENDENCY')
            elif dep.get('outcome')!='success' or not dep.get('evidence') or not times[dk][1] or not s or times[dk][1]>s: out.append('UNRESOLVED_DEPENDENCY')
        return out
    problems={k:issues(k,r) for k,r in index.items()}
    scope_history=defaultdict(list)
    for k,r in index.items():
        scope_history[k[:2]+(r.get("scope"),)].append(k)
    blocked=set()
    for scope, keys in scope_history.items():
        if any(not times[k][0] or not times[k][1] or problems[k] or not index[k].get("state") for k in keys): blocked.add(scope)
        if len({index[k].get("state") for k in keys})>1: blocked.add(scope)
    # Unknown scope may affect any scope in the same case.
    unknown_cases={k[:2] for k,r in index.items() if not r.get("scope")}
    # Dependency-bearing tasks are never redundancy candidates in this version.
    for k,r in index.items(): groups[k[:2]+(r.get('type'),)].append(k)
    for group in sorted(groups,key=str):
        prior={}; scopes=set(); states=set(); outcomes=defaultdict(set)
        keys=sorted(groups[group],key=lambda k:(times[k][0] is None,times[k][0] or datetime.max,k))
        for k in keys:
            r=index[k]; s,e,v=times[k]; sig=tuple(r.get(x) for x in MATCH); outcomes[sig].add(r.get('outcome'))
        for k in keys:
            r=index[k]; s,e,v=times[k]; sig=tuple(r.get(x) for x in MATCH); p=prior.get(sig); reasons=list(problems[k]); ref=None
            complete=all(sig) and s and e and v and r.get('source') and r.get('evidence') and r.get('verification')=='verified' and r.get('independent') is False and r.get('mandatory') is False and r.get('kind')=='analysis' and not r.get('dependencies')
            if problems[k]: c='insufficient_information'
            elif {'success','failure'}<=outcomes[sig]: c='conflicting_evidence'
            elif r.get('independent') is True: c='independent_verification'
            elif r.get('mandatory') is True: c='necessary_repetition'
            elif r.get('retry') and index.get(k[:2]+(r['retry'],),{}).get('outcome')=='failure': c='necessary_retry'
            elif r.get('outcome')!='success': c='unresolved_activity'
            elif not complete or r.get('retry'): c='insufficient_information'
            elif p and times[p][1]<=s and times[p][2]>=e and index[p]['evidence']==r['evidence']: 
                missing=candidate_gate(r,index[p],coverage_complete)
                if k[:2]+(r.get('scope'),) in blocked or k[:2] in unknown_cases: missing.append('STATE_HISTORY_UNCERTAIN')
                if missing: c='insufficient_information'; reasons.extend(missing)
                else: c='potentially_redundant'; ref=list(p)
            elif r.get('scope') in scopes and (r.get('scope'),r.get('state'),r.get('snapshot')) not in states: c='changed_state_investigation'
            elif scopes and r.get('scope') not in scopes: c='different_scope_investigation'
            else: c='insufficient_information'
            if complete and not problems[k] and r.get('outcome')=='success' and not r.get('retry') and len(outcomes[sig])==1:
                if not p or times[p][2]<v: prior[sig]=k
            scopes.add(r.get('scope')); states.add((r.get('scope'),r.get('state'),r.get('snapshot')))
            findings.append(dict(record=list(k),classification=c,reasons=reasons+[c.upper()],reference=ref,pattern_type=r.get('type'),fingerprint=hashlib.sha256(json.dumps([group,sig],ensure_ascii=True).encode()).hexdigest()))
    from .verifier import audit
    rejected=set(audit(index.values(),findings,coverage_complete))
    for f in findings:
        if tuple(f['record']) in rejected:
            f.update(classification='insufficient_information',reference=None,reasons=['INDEPENDENT_AUDIT_REJECTED'])
    findings.sort(key=lambda f:f['record'])
    return dict(capabilities=summarize(index.values(),coverage_complete, bool(blocked or unknown_cases)),coverage_complete=coverage_complete,engine=VERSION,schema=1,records=len(index),totals=dict(Counter(f['classification'] for f in findings)),findings=findings,labor={'confirmed_seconds':0,'potential_seconds':None,'reason':'Concurrency and active interval attribution not established; no savings inferred.'})
