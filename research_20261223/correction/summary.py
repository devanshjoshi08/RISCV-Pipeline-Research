"""Cross-check paired controls and report direction, capacity, and timing changes."""
from pathlib import Path
import statistics as st,sys,csv
D=Path(__file__).resolve().parent
def rows(file):
    with (D/(file+'.csv')).open() as f:return list(csv.DictReader(f))
def ipc(a):return int(a['instructions'])/int(a['cycles'])
def report(file):
    data=rows(file+'_timing')
    mappings={(r['case'],r['mode']):r for r in rows(file+'_map')}
    names='/'.join(dict.fromkeys(r['mode']for r in data if r['mode']!='identity'))
    print(f'case, CPI change % nopref and baseline, speedup {names}%, diff pp, overflow, SP alias, split reads')
    for n in dict.fromkeys(r['case']for r in data):
        v={(r['config'].split('.')[-1],r['mode']):r for r in data if r['case']==n}
        def scale(c,a='raw',b='byte'):return 100*(ipc(v[c,a])/ipc(v[c,b])-1)
        def gain(mode):return 100*(ipc(v['baseline',mode])/ipc(v['nopref',mode])-1)
        for c in ['baseline','nopref']:
            if (c,'identity')in v:assert v[c,'identity']['roi_sha']==v[c,'raw']['roi_sha']
            for (cfg,k),r in v.items():
                if cfg==c:assert mappings[n,k]['trace']==mappings[n,r['equal_input']]['trace']
        m=mappings[n,'byte']
        results=dict.fromkeys([m for c,m in v if m!='identity'])
        print(n,*[round(scale(c),3)for c in ['nopref','baseline']],*[round(gain(k),3)for k in results],round(gain('byte')-gain('raw'),3),m['overflow'],m['spaliases'],m['split_reads'])
def detail(file):
    data=rows(file+'_timing_detail')
    print('prf,early, no-prefetch Δ cycles, baseline Δ cycles, speedup raw/byte, Δ pp, added branch block per 1k instructions')
    for k in dict.fromkeys((r['prf'],r['early'])for r in data):
        g={(r['config'].split('.')[-1],r['mode']):r for r in data if (r['prf'],r['early'])==k}
        if len(g)!=4:continue
        configs=['nopref','baseline']
        def delta(c,f):return int(g[c,'byte'][f])-int(g[c,'raw'][f])
        s=[100*(ipc(g['baseline',m])/ipc(g['nopref',m])-1)for m in ['raw','byte']]
        print(*k,*[delta(c,'cycles')for c in configs],*[round(x,3)for x in [*s,s[1]-s[0]]],*[round(delta(c,'conditional_blocked')/850,2)for c in configs])
if __name__=='__main__':
    for file in sys.argv[1:] or ['pilot','triangle']:
        print('\n'+file)
        if (D/(file+'_timing_detail.csv')).exists():detail(file)
        else:report(file)
