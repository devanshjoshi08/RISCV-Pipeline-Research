"""Emit one row per assembly image with all models aligned on identical work."""
import csv,sys
from pathlib import Path
root=Path(__file__).resolve().parent
assert __debug__
def load(p):
    with (root/(p+'.csv')).open() as f:return {(r['program'],r['model']+r['mode']):r for r in csv.DictReader(f)}
runs=load('patterns')
tables={k:runs for k in ('ct30','ct31','ct38','ct39','cl30')}
if '--base' not in sys.argv:
    wire=load('../parity/wire_patterns')
    tables.update(wct30=wire,wct38=wire)
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['program','events']+[k+'_'+v for v in ('cycles','misses') for k in tables])
for name,code in runs:
    if code!='ct30':continue
    orig=runs[name,code]
    rows=[t[name,k.removeprefix('w')] for k,t in tables.items()]
    assert all(r[q]==orig[q] for r in rows for q in ['instructions','conditional','sha256'])
    w.writerow([name,orig['conditional']]+[r[z] for z in ['cycles','direction_miss'] for r in rows])
