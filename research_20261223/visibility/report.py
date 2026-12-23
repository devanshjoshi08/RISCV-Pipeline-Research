"""Compare directions on invariant hit sets. Include target-miss floor."""
from run import rows,labels,D
from collections import defaultdict
from statistics import median
import sys

def calculate(name,files,focus=False):
    panel=defaultdict(dict)
    for f in files:
        for r in rows(D/(f+'.csv')):
            if focus and r['suite']=='spec26':continue
            key=r['suite']+'/'+r['case']
            assert r['mode'] not in panel[key]
            panel[key][r['mode']]=r
    identical=['suite','case','roi','delay','packed','repair','entries','rng','seed','n','hits','hidden','target','flags','edge_sha','exe_sha']
    for d in panel.values():
        for k in identical:assert len({r[k]for r in d.values()})==1
        assert len({r['hist']for x,r in d.items()if x!='plain'})==1
    common=set.intersection(*(set(x)for x in panel.values()))
    def agg(mode,col):
        return sum(int(c[mode][col]) for c in panel.values())
    print('\n',name,len(panel),'cases',*(f'{x}={agg("split",x)}'for x in ['roi','hits','hidden','target']))
    print('mode misses nt_misses tage alloc_req delta_vs_split wins ties drop1_min max median_pct delta_mpki delta_pct_with_target')
    for mode in labels:
        if mode not in common:continue
        diff=[int(c[mode]['miss'])-int(c['split']['miss'])for c in panel.values()]
        pct=[100*y/int(c[mode]['miss'])for y,c in zip(diff,panel.values())if int(c[mode]['miss'])]
        p=sum(diff)
        print(mode,*(agg(mode,k)for k in ('miss','nt_miss','tage','alloc_req')),p,sum(x>0 for x in diff),diff.count(0),p-max(diff),p-min(diff),round(median(pct),3),round(p*1000/agg(mode,'roi'),5),round(p*100/(agg(mode,'miss')+agg(mode,'target')),4))
    print('case targets errors(both) saved_vs_both vs_hits vs_base vs_all')
    for key,c in panel.items():
        print(key,c['split']['target'],c['both']['miss'],*[int(c[m]['miss'])-int(c['split']['miss'])if m in c else '-' for m in ['both','hits','base','all']])
if __name__=='__main__':
    if len(sys.argv)>1:
        for tag in sys.argv[1:]:calculate(tag,[tag])
    else:
        calculate('x86 pilot',['pilot'])
        calculate('x86 remaining',['transfer'])
        calculate('gtrace+server remaining',['transfer'],True)
        calculate('gtrace+server',['pilot','transfer'],True)
