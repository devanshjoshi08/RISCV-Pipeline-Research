"""Cross-check the lane diagnostic against E10 and report all paired changes."""
import csv
from pathlib import Path
from statistics import geometric_mean
if not __debug__:
    raise ValueError('Enable checks')
def read(file):
    with Path(__file__).with_name(file).open() as f:
        return list(csv.DictReader(f))
a = {(r['pad'],r['program'],r['jump']):r for r in read('jump.csv')
     if r['predictor']=='g10' and r['jump']!='1'}
data = read('lane.csv')
b = {((r['pad'],r['program'],r['jump']),r['lane']):r for r in data}
assert len(b)==len(data)==80 and len(a)==40
print('Pad program jump-mode pairs no-repair changed native-cycles filtered-cycles delta')
for k,v in a.items():
    original, gated = b[k,'0'],b[k,'1']
    assert all(original[x]==y for x,y in v.items())
    assert all(gated[x]==v[x] for x in ('sha256','instructions','predictor'))
    for r in (original,gated):
        assert int(r['pairs'])>=int(r['exposed'])>=int(r['changed'])>=0
    delta=int(gated['cycles'])-int(original['cycles'])
    if not int(original['changed']):
        assert all(gated[x]==y for x,y in original.items() if x!='lane')
    print(*k,original['pairs'],original['exposed'],original['changed'],original['cycles'],gated['cycles'],delta)
for m in ('0','2'):
    for p in ['edn','matmult-int','statemate','sglib-combined','huffbench','all']:
        keys = [k for k in a if k[2]==m and (k[1]==p or p=='all')]
        ratios=[int(b[k,'1']['cycles'])/int(a[k]['cycles']) for k in keys]
        print('Mode',m,p,'changed histories across baseline cases',sum(int(b[k,'0']['changed']) for k in keys),
              'cycle change',f'{geometric_mean(ratios)-1:+.5%}','wins ties losses',
              sum(x<1 for x in ratios),ratios.count(1),sum(x>1 for x in ratios))
