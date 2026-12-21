"""Check the directed gate-level tests use identical stimuli and distinguish all arms."""
from pathlib import Path
import sys

root=Path(sys.argv[1])
def load(d,mode):
    data=[s.split() for s in (root/d/mode/'vectors.txt').read_text().splitlines()]
    assert len(data)==(512 if mode else 2048)
    assert all(len(r)==26 for r in data)
    return data

for d in ['raw_serial','phase_split','phase12']:
    for t in ('mapped','global','directed'):
        n=512 if t=='directed' else 2048
        assert f'PASS {n} transitions and {2*n} predictions' in (root/d/(t+'.test')).read_text()
    records=load(d,'directed')
    raw=load('raw_serial','directed')
    assert all(r[:-2]==e[:-2] for r,e in zip(records,raw))
    history=sum(r[-2]!=e[-2] for r,e in zip(records,raw))
    pairs=sum(r[-1]!=e[-1] for r,e in zip(records,raw))
    if d!='raw_serial': assert history and pairs
    print(d,'identical input rows',len(records),'history differences',history,'direction pair differences',pairs)
assert load('raw_serial','')==load('phase_split','')
print('Primary test alone has identical raw and period-two vectors')
