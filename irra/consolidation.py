"""Group observed patterns, never infer a root cause."""
from collections import defaultdict

def consolidate(result):
    groups=defaultdict(list)
    for f in result['findings']:
        if f['classification']=='potentially_redundant':
            groups[(f['record'][0],f['pattern_type'],tuple(f['reasons']))].append(f['record'])
    return [{'tenant':k[0],'pattern':k[1],'reason_codes':list(k[2]),'count':len(v),'sample_records':v[:3], 'interpretation':'matching recorded conditions; root cause unverified'} for k,v in sorted(groups.items(),key=lambda kv:(-len(kv[1]),kv[0]))]

def summary(result,limit=20):
    groups=consolidate(result)
    return {'engine':result['engine'],'records':result['records'],'totals':result['totals'],'labor':result['labor'],'group_count':len(groups),'shown_groups':groups[:limit],'omitted_groups':max(0,len(groups)-limit),'limitations':'Caller attestations are not independently authenticated. Direct-mode JSON retains individual references; compact output contains samples only. No authorization to omit checks.'}
