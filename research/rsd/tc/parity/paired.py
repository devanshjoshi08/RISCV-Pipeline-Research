"""Unmodified and repaired long folds crossed with raw and P12 on RSD."""
import csv,sys,statistics as st
from pathlib import Path
here=Path(__file__).resolve().parent
assert __debug__
def read(file):
    with (here/(file+'.csv')).open() as f:
        return {(r['program'],r['mode']):r for r in csv.DictReader(f) if r['model']=='ct' and r['mode'] in ('30','38')}
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('cohort variant reference n geo_cycle_pct wins ties losses delta_cycles delta_misses min_omit_pct max_omit_pct best worst'.split())
for tag,groups in [('dev26',['dev','eight']),('new11',['new']),('controlled',['patterns'])]:
    data={}
    for g in groups:
        for arm,f in [('base',('../in_core/' if g=='patterns' else '../run/')+g),('wire','wire_'+g)]:
            for (p,m),r in read(f).items():
                data[p,arm+m]=r
    names=sorted({p for p,k in data})
    assert len(data)==4*len(names)
    for x,y in [('base38','base30'),('wire38','wire30'),('wire30','base30'),('wire38','base38'),('wire38','base30')]:
        ratios=[];cyc=miss=0
        for p in names:
            a,b=data[p,x],data[p,y]
            assert all(a[k]==b[k] for k in ['instructions','sha256','conditional'])
            ratios.append(int(a['cycles'])/int(b['cycles']))
            cyc+=int(a['cycles'])-int(b['cycles']);miss+=int(a['direction_miss'])-int(b['direction_miss'])
        pct=lambda v:f'{100*(st.geometric_mean(v)-1):+.6f}'
        omits=[ratios[:j]+ratios[j+1:] for j in range(len(ratios))]
        out.writerow([tag,x,y,len(names),pct(ratios),sum(z<1 for z in ratios),ratios.count(1),sum(z>1 for z in ratios),cyc,miss,
          pct(min(omits,key=st.geometric_mean)),pct(max(omits,key=st.geometric_mean)),names[ratios.index(min(ratios))],names[ratios.index(max(ratios))]])
