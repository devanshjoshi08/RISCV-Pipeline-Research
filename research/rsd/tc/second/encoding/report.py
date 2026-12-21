"""Run inside scratch. Require all proofs, logic tests, area and path data."""
from pathlib import Path
import csv,gzip
from hashlib import sha256

def rows(file):
    with open(file) as f: return list(csv.DictReader(f))

data=rows('paths.csv')
cost=rows('cost.csv')
out=[]
for d in ['raw','long','joint','projection','stride','code','shuffled']:
    entries=[r for r in data if r['design']==d]
    area=next(r for r in cost if r['design']==d)
    assert all(r['design_extrapolated']==r['design_overloaded']=='0' for r in entries)
    row=dict(design=d,area_um2=area['area_um2'],abc_ps=area['delay_ps'])
    for col,src,dst in [('history_read','history','read_keys'),('prediction_read','predicted_bit','read_keys'),
                        ('fetch_enable_read','fetch_enable','read_keys'),('saved_read','saved','read_keys'),
                        ('all_training','','write_keys'),('all_outputs','','')]:
        selected=[r for r in entries if (not src or src==r['source']) and r['target'].startswith(dst)]
        row[col+'_ps']=max(selected,key=lambda r:float(r['ps']))['ps']
    out.append(row)
with Path('summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=out[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(out)
evidence=[]
for name,checks in [('proof',4),('gates',9)]:
    log=Path(name+'.log').read_bytes()
    assert log.count(b'SAT proof finished - no model found: SUCCESS!')==checks
    assert b'ERROR:' not in log
    Path(name+'.log.gz').write_bytes(gzip.compress(log,mtime=0))
    evidence.append(f'{name}: {checks} SAT proofs passed')
for name in ('folds.log','integer.log','gate.log','fold_check.log'):
    log=Path(name).read_text()
    if name in ('gate.log','fold_check.log'): assert log.startswith('PASS ')
    evidence.append(log.strip())
for f in ['cone.sv','instrument.sv','vectors.txt','fold_vectors.txt','fold_stride.sv','fold_code.sv','fold_shuffled.sv']:
    evidence.append(f'{sha256(Path(f).read_bytes()).hexdigest()}  {f}')
Path('evidence.txt').write_text('\n'.join(evidence)+'\n')
print(Path('summary.csv').read_text(),end='')
