from pathlib import Path
import csv,statistics as stat
from collections import defaultdict
import sys
assert __debug__
here=Path(__file__).resolve().parent
def rows(file):
    with (here/(file+'.csv')).open() as stream:return list(csv.DictReader(stream))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('cohort rotation code misses delta_errors mean_delta_per_1000_conditionals wins ties losses'.split())
for label,n in [('rv',26),('x86',57),('new',11)]:
    allrows=rows(label)
    data={(r['program'],int(r['rotation'])):r for r in allrows}
    assert len(data)==len(allrows)==8*n
    if label=='rv':
        for r in rows('../screen/rv'):
            mode={'30':'raw','31':'p2','38':'p12','41':'union12'}.get(r['mode'])
            if mode and r['delay']=='0':
                assert data[r['program'],0][mode]==r['misses']
    if label=='x86':
        for r in rows('../regions/middle'):
            mode={'30':'raw','31':'p2','38':'p12','39':'marker','41':'union12'}.get(r['mode'])
            if mode and r['delay']=='0' and r['bits']=='4096':
                assert data[r['program'],0][mode]==r['tage']
    if label=='new':
        for r in rows('../unseen/audit'):
            assert data[r['program'],0]['branches']==r['conditional']
    for i in range(8):
        a=[r for (p,k),r in data.items() if k==i]
        assert len(a)==n
        for key in ['p2','p12','marker','union12']:
            weighted=defaultdict(list)
            for r in a:
                p=r['program']
                weighted[p.partition('-')[0] if label=='x86' else p].append(1000*(int(r[key])-int(r['raw']))/int(r['branches']))
            vals=[stat.mean(v) for v in weighted.values()]
            assert len(vals)==(16 if label=='x86' else n)
            total=sum(int(r[key]) for r in a)
            w.writerow([label,i,key,total,total-sum(int(r['raw']) for r in a),f'{stat.mean(vals):+.7f}',
                sum(v<0 for v in vals),vals.count(0),sum(v>0 for v in vals)])
