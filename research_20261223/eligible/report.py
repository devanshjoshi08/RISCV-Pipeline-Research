from pathlib import Path
import statistics as s,csv,sys
from collections import defaultdict
D=Path(__file__).resolve().parent
def read(tag):return list(csv.DictReader((D/(tag+'.csv')).open()))
def check(tag):
    panel=defaultdict(dict)
    for r in read(tag):panel[r['case']][int(r['mode'])]=r
    print('\n',tag,len(panel),'intervals')
    modes=sorted(set.intersection(*(set(g)for g in panel.values())))
    assert len(modes)>1
    for n,d in panel.items():
        for k in ['trace_sha','stream','roi','hits','missed_t','hidden','forced']:assert len({r[k]for r in d.values()})==1
        if all(not int(r['fast'])for r in d.values()):assert len({r['wpath']for r in d.values()})==1
    print('policy = both0 hits1 split2 base3 all4 pc5 eager7')
    print('mode roi hit target hidden forced hit_err cond_miss all_miss cycles updates peaks[context,queue]')
    for m in modes:
        print(m,*(sum(int(d[m][k])for d in panel.values())for k in ['n','hits','missed_t','hidden','forced','hit_err','cond','miss','cycles','eligible']),*[max(int(d[m][k])for d in panel.values())for k in ['peak_ctx','peak']])
    print('ref new hit_delta IPC_geomean% wins drop1_min max')
    def speed(x,y):
        return (int(y['instructions'])*int(x['cycles']))/(int(y['cycles'])*int(x['instructions']))
    for k in (2,5):
        if k not in modes:continue
        for m in modes:
            if m==k:continue
            speeds=[speed(d[m],d[k])for d in panel.values()]
            pct=lambda vals:100*(s.geometric_mean(vals)-1)
            drop=[pct(speeds[:i]+speeds[i+1:])for i in range(len(speeds))if len(speeds)>1]or [pct(speeds)]
            print(m,k,sum(int(d[m]['hit_err'])-int(d[k]['hit_err']) for d in panel.values()),round(pct(speeds),4),sum(v>1 for v in speeds),round(min(drop),4),round(max(drop),4))
    print('case ref vs split hit_delta cond_delta cycles_saved delta_cond_span IPC%')
    for n,d in panel.items():
        if 2 not in d:continue
        b=d[2]
        for m in modes:
            if m==2:continue
            a=d[m];delta=lambda k:int(a[k])-int(b[k])
            print(n,m,delta('hit_err'),delta('cond'),delta('cycles'),sum(delta('span_'+k)for k in ['hit','btb','target']),round(100*(speed(a,b)-1),4))
if __name__=='__main__':
    for tag in sys.argv[1:]or['pilot']:check(tag)
