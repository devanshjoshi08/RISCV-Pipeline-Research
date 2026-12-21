"""Recompute aggregate timing, paired contrasts and sensitivity by application."""
from pathlib import Path
import csv
import hashlib
import json
import lzma
from statistics import geometric_mean
import sys

HERE=Path(__file__).resolve().parent
GROUPS=('int','fp','media','compress','infra','web')
MODES=(30,31,32,33)


def load(folder,modes):
    with (folder/'results.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    data={(r['program'],int(r['mode'])):r for r in rows}
    logs=json.loads(lzma.decompress((folder/'logs.json.xz').read_bytes()))
    assert len(data)==len(rows)==len(logs)==len(GROUPS)*len(modes)
    for g in GROUPS:
        for m in modes:
            r=data[g,m]
            txt=logs[g+'_'+r['policy']]
            assert hashlib.sha256(txt.encode()).hexdigest()==r['log_sha256']
            assert int(r['instructions'])==2_000_000 and r['conditional']==data[g,30]['conditional']
            assert int(r['misses'])<=int(r['conditional']) and 'Read 2400000 instrs' in txt
            assert int(r['updates'])+int(r['pending'])==int(r['full_conditional'])
    return data


def compare(data,base,field='cycles',mode=31):
    ratios=[int(data[g,mode][field])/int(data[g,base][field]) for g in GROUPS]
    leave_one=[geometric_mean(ratios[:i]+ratios[i+1:]) for i in range(len(GROUPS))]
    errors='full_misses' if field=='full_cycles' else 'misses'
    diffs=[int(data[g,mode][errors])-int(data[g,base][errors]) for g in GROUPS]
    print(f'{mode} vs {base} {field} {geometric_mean(ratios)-1:+.5%} '
          f'W/T/L {sum(q<1 for q in ratios)}/{ratios.count(1)}/{sum(q>1 for q in ratios)} '
          f'leave-one-out {min(leave_one)-1:+.5%} to {max(leave_one)-1:+.5%} '
          f'net misses {sum(diffs):+,} miss W/T/L '
          f'{sum(x<0 for x in diffs)}/{diffs.count(0)}/{sum(x>0 for x in diffs)}')
    if field=='cycles' and mode==31:
        if base==30:
            exposure='changed_vs_raw'
            cand='errors_on_changed'
            ctrl='raw_errors_on_changed'
            ref=mode
        else:
            exposure='age_active' if base==32 else 'period_difference'
            cand=ctrl='errors_on_age' if base==32 else 'errors_on_period_difference'
            ref=base
        n=sum(int(data[g,mode][exposure]) for g in GROUPS)
        changed=sum(int(data[g,mode][cand])-int(data[g,ref][ctrl]) for g in GROUPS)
        print(f'  {n:,} differing histories, net errors at different histories {changed:+,}, at equal histories {sum(diffs)-changed:+,}')
    return ratios


if not __debug__:
    raise RuntimeError('Use unoptimized Python')
data=load(HERE,MODES)
earlier=load(HERE.parent/'cbp-time',MODES[:3])
print('| Group | Raw 30 | Phase | No age | Period one |')
print('|---|---:|---:|---:|---:|')
for g in GROUPS:
    cells=[f"{int(data[g,m]['cycles']):,} / {int(data[g,m]['misses']):,}" for m in MODES]
    print('| '+g+' | '+' | '.join(cells)+' |')
print()
print('Total conditional branches per policy',sum(int(data[g,30]['full_conditional']) for g in GROUPS))
print('Measured conditional branches per policy',sum(int(data[g,30]['conditional']) for g in GROUPS))
for m in MODES:
    cycles=sum(int(data[g,m]['cycles']) for g in GROUPS)
    misses=sum(int(data[g,m]['misses']) for g in GROUPS)
    print(f'Mode {m} totals {cycles:,} cycles and {misses:,} errors ({misses/12000:.6f} MPKI)')
for base in (30,32,33):
    compare(data,base)
compare(data,30,mode=32)
compare(data,30,mode=33)
print('Including all warm-up instructions')
for base in (30,32,33):
    compare(data,base,'full_cycles')
print('Earlier and later window changes versus raw 30')
for g in GROUPS:
    changes=[]
    for x in (earlier,data):
        d=int(x[g,31]['cycles'])/int(x[g,30]['cycles'])-1
        err=int(x[g,31]['misses'])-int(x[g,30]['misses'])
        changes.append(f'{d:+.5%} cycles {err:+,} errors')
    print(g,' / '.join(changes))
for field in ('pending','peak','min_delay','max_delay','tail_cycles'):
    values=[int(r[field]) for r in data.values()]
    print(field,min(values),max(values))
