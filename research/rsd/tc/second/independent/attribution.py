"""Join checked site labels to observed direction changes without apportioning cycles."""
from pathlib import Path
import csv
import sys

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE=Path(__file__).resolve().parent


def read(name):
    with (HERE/(name+'.csv')).open(newline='') as inp:
        rows=list(csv.DictReader(inp))
    result={(r['program'],int(r['pc'])):r for r in rows}
    assert len(rows)==len(result)==601
    return result


ident, loc, per = map(read,('sites','locations','periods'))
assert ident.keys()==loc.keys()==per.keys()
for key,r in ident.items():
    assert all(r[k]==loc[key][k]==per[key][k] for k in ('count','taken'))
    assert all(r[k]==loc[key][k] for k in ('word','target'))
    assert sum(int(loc[key][g]) for g in ('other','kernel','initialization'))==int(r['count'])
    assert sum(int(loc[key][g])>0 for g in ('other','kernel','initialization'))>1 or loc[key]['category']!='mixed'
    assert per[key]['majority']==str(int(2*int(r['taken'])>=int(r['count'])))
    for w in ('32','64'):
        assert 0<=int(per[key]['break'+w])<=int(per[key]['active'+w])<=int(per[key]['p'+w])<=int(r['count'])

out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('scope group sites visits candidate base lower higher gross_saved gross_added delta_errors'.split())
for field in ('joint_minus_raw','bothJ_minus_both','joint_minus_both'):
    m,b=field.split('_minus_')
    for scope,labels in [('location',{k:r['category'] for k,r in loc.items()}),
                         ('p32',{k:'present' if int(r['p32']) else 'absent' for k,r in per.items()}),
                         ('p64',{k:'present' if int(r['p64']) else 'absent' for k,r in per.items()})]:
        for g in sorted(set(labels.values())):
            matching=[ident[k] for k,s in labels.items() if s==g]
            d=[int(r[m])-int(r[b]) for r in matching]
            assert d==[int(r[field]) for r in matching]
            out.writerow([scope,g,len(d),sum(int(r['count']) for r in matching),m,b,sum(x<0 for x in d),
                          sum(x>0 for x in d),-sum(min(x,0) for x in d),sum(max(x,0) for x in d),sum(d)])
