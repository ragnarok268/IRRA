"""Explicit prerequisites; coverage is a caller attestation, not inferred."""
from collections import Counter
REGISTRY={
 'frequency': {'level':1,'required':('type',),'conclusion':'recorded activity counts','unsupported':'necessity'},
 'chronology': {'level':1,'required':('start','end'),'conclusion':'recorded timestamp order','unsupported':'actual event order'},
 'outcomes': {'level':1,'required':('outcome',),'conclusion':'recorded outcomes','unsupported':'verified containment'},
 'scope_comparison': {'level':2,'required':('type','scope'),'conclusion':'recorded scope frequencies','unsupported':'redundancy'},
 'redundancy': {'level':3,'required':('type','scope','input','snapshot','state','start','end','valid_until','source','evidence','verification','independent','mandatory','kind','dependencies','retry','outcome'),'conclusion':'review candidate only','unsupported':'authorization to omit checks'},
 'labor': {'level':4,'required':('actor','active_intervals'),'conclusion':'none in this version','unsupported':'labor savings'},
}
def present(r,k):
    return k in r and (r[k] is not None or k=='retry') and (r[k]!='')
def candidate_gate(a,b,coverage):
    missing=[]
    if not coverage: missing.append('COVERAGE_UNATTESTED')
    for r in (a,b):
        if any(not present(r,k) for k in REGISTRY['redundancy']['required']): missing.append('MISSING_PREREQUISITE')
        if r.get('evidence_validated') is not True: missing.append('EVIDENCE_VALIDITY_UNATTESTED')
    return sorted(set(missing))
def summarize(records,coverage,invalidated=False):
    counts=Counter(); missing={k:Counter() for k in REGISTRY}; frequency=Counter(); scopes=Counter(); n=0
    for r in records:
        n+=1
        if r.get('type'): frequency[(r['tenant'],r['case'],r['type'])]+=1
        if r.get('type') and r.get('scope'): scopes[(r['tenant'],r['case'],r['type'],r['scope'])]+=1
        for name,spec in REGISTRY.items():
            absent=[k for k in spec['required'] if not present(r,k)]
            if name=='redundancy' and r.get('evidence_validated') is not True: absent.append('evidence_validated')
            missing[name].update(absent)
            if not absent: counts[name]+=1
    result={}
    for name,spec in REGISTRY.items():
        state='available' if n and counts[name]==n else 'partially available' if counts[name] else 'unavailable'
        if name=='labor' or (name=='redundancy' and not coverage): state='restricted'
        if name=='redundancy' and coverage and invalidated: state='invalidated'
        result[name]={**spec,'state':state,'eligible_records':counts[name],'missing':dict(sorted(missing[name].items()))}
    return {'registry':result,'frequency':[{'key':list(k),'count':v} for k,v in sorted(frequency.items())],'scope_frequency':[{'key':list(k),'count':v} for k,v in sorted(scopes.items())]}
