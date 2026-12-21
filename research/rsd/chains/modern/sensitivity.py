"""Joint relocation control after leaving out each workload category."""
import sys,csv
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from verify import groups,report
write=sys.argv[1:]==['--write']
assert write or not sys.argv[1:]
rows=list(csv.DictReader((d/'strata.csv').open()))
out=[]
for profile in ['pilot2','reserved2']:
    for cell in ['pip','key','base','both','mpp']:
        for omitted in ['none']+groups:
            a=[r for r in rows if r['profile']==profile and r['variant']==cell and r['phase']=='1' and r['window'][2:]!=omitted]
            assert len(a)==(6-(omitted!='none'))*(1+(profile=='pilot2'))
            def tot(field):return sum(float(r[field]) for r in a)
            den=tot('charge')
            raw=tot('observed')
            expected=tot('joint')
            assert 0<=raw<=den and 0<=expected<=den
            out.append(dict(profile=profile,variant=cell,omit=omitted,charge=int(den),observed=int(raw),
                            share=round(raw/den,6),expected=round(expected/den,6),difference=round((raw-expected)/den,6),
                            passes=int(raw-expected>=0.1*den)))
report(d/'sensitivity.csv',out,write)
print('MPP exceeds paired control by 10 points with each omission?',all(r['passes'] for r in out if r['variant']=='mpp'))
