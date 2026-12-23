import csv,statistics,itertools
from collections import defaultdict
from pathlib import Path
D=Path(__file__).resolve().parent
print('panel method trials reached protected max first rounds one-path rounds restricted rounds retry% any_retry_batch4% head_equiv_fraction')
for p in sorted(D.glob('*.late*.csv')):
    by=defaultdict(list)
    for line in csv.DictReader(p.open()):
        by[line['sampler']].append({k:int(v)for k,v in line.items()if k not in ['model','sampler','shape']})
    for m,t in by.items():
        assert len(t)==(16 if m=='greedy'else 256)
        def avg(k):return round(statistics.mean(r[k]for r in t),3)
        for r in t:
            assert 1<=r['reached']<=r['context_union']<=r['tree_union']<=r['siblings']<=r['nodes']
            assert r['context_union']<=r['guarded']<=r['nodes']
            for policy in ('first','untruncated','restricted'):
                assert r['reached']<=r[policy]<=r['nodes']
                assert 1<=r[policy+'_passes']<=r['reached']
        blocks=defaultdict(list)
        for r in t:blocks[r['prefix'],r['context']//4,r['draw']].append(r)
        assert all(len(x)==4 for x in blocks.values())
        retry=statistics.mean(r['restricted_passes']>1 for r in t)
        anyretry=statistics.mean(any(r['restricted_passes']>1 for r in v)for v in blocks.values())
        mac=statistics.mean(r['guarded']/r['nodes']+r['rows']/r['vocab']for r in t)
        print(p.stem,m,len(t),avg('reached'),avg('guarded'),max(r['guarded']for r in t),*(avg(k)for k in ('first','first_passes','untruncated','untruncated_passes','restricted','restricted_passes')),round(100*retry,2),round(100*anyretry,2),round(mac,4))
