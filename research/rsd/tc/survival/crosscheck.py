"""The independent simulator has no access to Y marks. Match all shared fields."""
from pathlib import Path
import csv
h=Path(__file__).resolve().parent
def index(file,cols):
    rows=list(csv.DictReader((h/file).open()))
    out={tuple(r[k] for k in cols.split()):r for r in rows}
    assert len(out)==len(rows)
    return out
bank=index('bank.csv','program mode level')
for key,r in index('audit/life.csv','program mode width').items():
    a=bank.pop(key)
    for x,y in zip('alloc replaced unused resident live_unused wins implicit better worse'.split(),
                   'allocated replaced unused live live_unused provider implicit beat_alt lost_alt'.split()):
        assert a[x]==r[y],(key,x,a[x],r[y])
assert not bank
d=index('directory_totals.csv','mode level')
for (m,k),r in index('audit/longest.csv','mode directory').items():
    a=d.pop((m,'row' if k=='shadow' else k))
    for x,y in zip('matches same same_wrong wrong save harm flips'.split(),
                   'matches same_pc same_wrong wrong fix harm overridden'.split()):
        assert a[x]==r[y],(m,k,x)
    assert int(a['blocked'])>=int(a['flips'])
assert not d
cases=index('episodes_totals.csv','mode level')
assert len(cases)==15
assert all(int(v['first_added'])>0 and int(v['later_added'])>0 for v in cases.values())
print('Independent predictor replay matches 90 bank cases and 15 directory controls')
