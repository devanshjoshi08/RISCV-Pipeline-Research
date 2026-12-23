"""Paired variant and depth reports. One vote per named window, pooled and medians."""
from pathlib import Path
import csv,statistics as st
D=Path(__file__).resolve().parent
groups=['pip','spec26','server','gtrace_v2']
def analyze(group,variant=7):
    v=[r for r in csv.DictReader((D/(group+'_second.csv')).open())if int(r['variant'])==variant]
    traces=sorted(set(r['trace']for r in v))
    by={(r['policy'],r['trace'],int(r['seed'])):r for r in v}
    assert len(v)==len(by)
    def total(p,k):return sum(int(r[k])for r in v if r['policy']==p)/2
    def hist(p):
        a=[total(p,'b'+str(j))for j in range(6)]
        assert sum(a)==total(p,'alloc')
        return [j/sum(a)for j in a]
    ref=hist('all32')
    print(group,'v',variant,'policy, save(seed0,11), per-case + −, median, total alloc, mean bank, TV vs all32, misses excluding top 2 effect (base minus policy)')
    for p in dict.fromkeys(r['policy']for r in v):
        gains=[]
        for key in traces:
            z=[]
            for seed in [0,11]:
                r=by[p,key,seed]
                z.append(int(r['base'])-int(r['errors']))
            gains.append(z)
        one=[st.mean(z)for z in gains]
        h=hist(p)
        print(p,*map(sum,zip(*gains)),sum(x>0 for x in one),sum(x<0 for x in one),round(st.median(one),1),round(total(p,'alloc')),round(sum(i*y for i,y in enumerate(h)),3),round(50*sum(abs(x-y)for x,y in zip(h,ref)),3),round(sum(sorted(one)[:-2]),1))
if __name__=='__main__':
    for group in groups:
        analyze(group);analyze(group,10)
