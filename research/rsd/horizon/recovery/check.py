"""Check matched aggregates and the predeclared screen without the simulator."""
import csv, tarfile
from pathlib import Path
from statistics import median
from collections import Counter
assert __debug__
here=Path(__file__).resolve().parent
base=here.parents[1]/'tc'/'second'
with (here/'trials.csv').open() as stream:
    rows=list(csv.DictReader(stream))
indexed={(row['group'],row['program']):row for row in rows}
assert len(indexed)==len(rows)==17
keep=True
for g,folder,inputs,num in [('new9','validation','newapps',9),('eight','blind','finalapps',8)]:
    with (base/inputs/'manifest.csv').open() as f:
        names=[r['program'] for r in csv.DictReader(f)]
    assert len(names)==len(set(names))==num
    table={}
    with tarfile.open(base/folder/'guard.tar.xz','r|xz') as ar:
        for member in ar:
            if not member.name.endswith('_exit.log'):continue
            p=member.name[:-9]
            data=ar.extractfile(member).read()
            assert data.count(b'OBS cycles=')==data.count(b' done=1\n')==1
            assert data.startswith(b'TRIP 1\nTC_HISTORY W=64 K=56 P=12 enabled=0\nTC_LOCAL cap=63 enabled=0\nTC_SHORT W=32 K=24 P=12 enabled=0\n')
            obs=dict(field.split('=') for field in data.decode().splitlines()[-1].split()[1:])
            r={k:int(v) for k,v in indexed.pop((g,p)).items() if k not in ('group','program')}
            assert all(r[k]==int(obs[k]) for k in 'cycles retired cond errors redirects memory ordering'.split())
            assert min(r.values())>=0
            assert r['conditional']+r['memory']+r['ordering']<=r['redirects']
            assert r['post']+r['replaced']<=r['conditional']
            assert r['replay']>=r['exposed']>=r['episodes'] and r['conditional']>=r['episodes']
            assert r['post']>=r['missing']>=r['stable']>=r['strict']>=r['all_four']
            table[p]=r
    assert set(names)==set(table)
    total=sum((Counter(r) for r in table.values()),Counter())
    rate=lambda num,den:round(1000*num/den,6)
    ok=sum(1000*r['strict']>=r['cycles'] for r in table.values())
    hit=ok*2>=num and 1000*total['strict']>=total['cycles']
    keep &= hit
    leave=[rate(total['strict']-x['strict'],total['cycles']-x['cycles']) for x in table.values()]
    print(g,'programs meeting threshold',ok,'/',num,'aggregate pass',1000*total['strict']>=total['cycles'])
    for k in 'cycles conditional replaced replay exposed episodes post missing stable strict all_four'.split():
        print(' ',k,total[k])
    for field in ('exposed','missing','strict','all_four'):
        print(' ',field,'per 1000 cycles',rate(total[field],total['cycles']))
    print('  strict median',median(rate(x['strict'],x['cycles']) for x in table.values()),
          'omit-one aggregate range',min(leave),max(leave))
assert not indexed
print('KEEP' if keep else 'KILL')
