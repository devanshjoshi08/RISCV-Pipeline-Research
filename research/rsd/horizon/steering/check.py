"""Reproduce the online selector comparisons from the complete simulator logs."""
import csv,sys,io,json,re,lzma
from collections import Counter,defaultdict
from pathlib import Path
d=Path(__file__).resolve().parent
write=sys.argv[1:2]==['--write']
paths=sys.argv[1+int(write):]
assert len(paths)<=1 and (not write or paths)
def load(file):return json.loads(lzma.decompress(file.read_bytes()))
stock=load(d.parents[1]/'tc/cbp/logs.json.xz')
file=d/'logs.json.xz'
if paths:
    logs={f.parent.name:f.read_text() for f in Path(paths[0]).glob('*/sim.log')}
    assert len(logs)==72
    if write:file.write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode()))
else:logs=load(file)
def save(name,rows):
    s=io.StringIO()
    writer=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    if write:(d/name).write_text(s.getvalue())
    else:assert (d/name).read_text()==s.getvalue()
def epochs(log):
    assert 'Read 2400000 instrs' in log
    ep=[]
    for i,line in enumerate(log.split('EPOCH       Instr')[1].splitlines()[1:8]):
        a=line.split()
        assert int(a[0])==i and int(a[1])==(400000 if i<6 else 0)
        ep.append(tuple(int(a[j]) for j in [2,4,5,10]))
    assert len(ep)==7
    return ep
names=['full','intermediate','miss','duration','net','weighted']
rows=[]
by=defaultdict(Counter)
controls={(r['window'],r['category']):r for r in csv.DictReader((d.parent/'overrides/runs.csv').open()) if r['mode']=='stock'}
assert len(controls)==12
for (k,g),f in controls.items():
    name=k+'_'+g+'_'
    for i,p in enumerate(names):
        log=logs.pop(name+str(i))
        line,=re.findall(r'^ROUTE ([0-9 ]+)\n',log,re.M)
        mode,n,seen,possible,flips,fix,harm,wrong,base,updates,evicts,sat,pending=map(int,line.split())
        ep=epochs(log)
        cy,branches,misses,wp=map(sum,zip(*ep[1:]))
        assert i==mode and n==branches==int(f['branches']) and wrong==misses
        assert base==wrong+fix-harm and flips==fix+harm<=possible<=branches
        assert flips<=seen<=branches and 0<=evicts<=updates<=n and 0<=sat<=updates
        if i==0:
            assert re.sub(r'^ROUTE [0-9 ]+\n','',log,flags=re.M)==stock[name+'-1']
            assert seen==n and possible==flips==int(f['changes']) and fix==int(f['fix']) and harm==int(f['harm'])
        if i==1:assert seen==flips==0 and wrong==base
        if i>=2:
            warm=ep[0][1]
            assert seen<=512*(((n+warm-1)//4096)-(warm//4096)+1)
        a=Counter(cycles=cy,branches=n,misses=wrong,wrong_path=wp,uses=seen,possible=possible,flips=flips,fix=fix,harm=harm,
                  intermediate_errors=base,updates=updates,evictions=evicts,saturations=sat,pending=pending)
        rows.append(dict(window=k,category=g,policy=p,**a))
        for tag in [g,'all']+(['without_web'] if g!='web' else []):by[tag,p].update(a)
assert not logs
save('runs.csv',rows)
summary=[]
for (g,p),a in by.items():
    changes={'vs_'+q:round(100*(a['cycles']/by[g,q]['cycles']-1),6) for q in names}
    summary.append(dict(group=g,policy=p,**a,**changes))
save('summary.csv',summary)
r={a['group']:a for a in summary if a['policy']=='weighted'}
wins=[sum(a['vs_'+p]<0 for g,a in r.items() if g not in ('all','without_web')) for p in names[2:5]]
ok=all(r['all']['vs_'+p]<=-0.25 and r['without_web']['vs_'+p]<0 for p in names[2:5])
print('72 live runs verified. Weighted wins over miss, duration, net',wins,'gate',min(wins)>=4 and ok and r['all']['vs_full']<=0.25)
