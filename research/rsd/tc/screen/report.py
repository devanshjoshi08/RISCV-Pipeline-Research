from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def read(f):
    with f.open() as s:return list(csv.DictReader(s))
print('cohort delay mode differences_vs_raw wins/ties/losses no_best no_worst delta_vs_p2 changed_keys direct_net')
for ds in ['rv','arm','spec','late']:
    logs=read(root/(ds+'.csv'))
    data={(r['program'],int(r['delay']),int(r['mode'])):r for r in logs}
    programs=sorted({i[0] for i in data})
    assert len(logs)==len(data)==len(programs)*14
    if ds!='arm':
        for r in read(root.parents[1]/'e28'/(ds+'-cap.csv')):
            if int(r['bits'])==4096 and int(r['mode']) in (30,31):
                ref=data[r['program'],int(r['delay']),int(r['mode'])]
                assert r['tage']==ref['misses'] and r['count']==ref['conditional']
    for d in (0,16):
        for m in [31,38,40,41,42,43]:
            rows=[data[p,d,m] for p in programs]
            diff=[int(r['regressed'])-int(r['corrected']) for r in rows]
            for p,v,r in zip(programs,diff,rows):
                assert v==int(r['misses'])-int(data[p,d,30]['misses'])
            def agg(m,k='misses'):return sum(int(data[p,d,m][k]) for p in programs)
            print(ds,d,m,sum(diff),f'{sum(v<0 for v in diff)}/{diff.count(0)}/{sum(v>0 for v in diff)}',
                  sum(diff)-min(diff),sum(diff)-max(diff),agg(m)-agg(31),agg(m,'changed'),agg(m,'changed_better'))
