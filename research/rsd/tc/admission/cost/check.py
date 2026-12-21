"""Offline checks for archived ABC results and equivalence outcomes."""
import csv,re,gzip
from pathlib import Path
root=Path(__file__).resolve().parent
assert __debug__
def rows(file):
    with (root/file).open() as stream:return list(csv.DictReader(stream))
data=gzip.decompress((root/'mapping.log.gz').read_bytes()).decode()
cost=rows('cost.csv')
sweep=rows('sweep.csv')
assert len(cost)==len({r['name'] for r in cost})==13
assert len(sweep)==65==len({(r['name'],r['load_ff'],r['slew_ps']) for r in sweep})
assert data.count('SAT proof finished - no model found: SUCCESS!')==14
assert 'FAIL!' not in data
group=re.findall(r'^ABC: WireLoad .*?Gates =\s*(\d+).*?Area =\s*([0-9.]+).*?Delay =\s*([0-9.]+) ps',data,re.M)
for (g,a,d),r in zip(group,cost,strict=True):
    assert g==r['gates'] and abs(float(a)-float(r['um2']))<=.005001 and d==r['abc_ps']
    tests=[p for p in sweep if p['name']==r['name']]
    assert len(tests)==5 and {k:r[k] for k in tests[0]} in tests
for row in sweep:
    assert float(row['total_ps'])==max(float(row[k] or 0) for k in ['h_ps','y_ps','ctrl_ps'])
print('Fourteen SAT outcomes, thirteen maps and 65 local delay rows verified')
