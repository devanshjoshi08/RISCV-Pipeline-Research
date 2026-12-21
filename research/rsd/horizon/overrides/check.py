"""Reconcile each mode with all simulator epochs and the original stock predictor."""
from pathlib import Path
from collections import Counter,defaultdict
import lzma,json,sys,csv,re,io
d=Path(__file__).resolve().parent
tc=d.parents[1]/'tc/cbp'
def read(f):return json.loads(lzma.decompress(f.read_bytes()))
original=read(tc/'logs.json.xz')
file=d/'logs.json.xz'
write=sys.argv[1:2]==['--write']
paths=sys.argv[1+int(write):]
assert len(paths)<=1 and (not write or paths)
if paths:
    data={f.parent.name:f.read_text() for f in Path(paths[0]).glob('*/sim.log')}
    assert len(data)==72
    if write:file.write_bytes(lzma.compress(json.dumps(data,sort_keys=True).encode()))
else:data=read(file)
def epochs(log):
    assert 'Read 2400000 instrs' in log
    a=[]
    for i,row in enumerate(log.split('EPOCH       Instr')[1].splitlines()[1:8]):
        r=row.split()
        assert int(r[0])==i and int(r[1])==(400000 if i<6 else 0)
        a.append(tuple(int(r[k]) for k in (2,4,5,10)))
    n,wrong=map(int,re.search(r'^CondDirect\s+(\d+)\s+(\d+)',log,re.M).groups())
    assert len(a)==7 and tuple(map(sum,zip(*a)))[1:3]==(n,wrong)
    return a
def save(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    if write:(d/name).write_text(s.getvalue())
    else:assert s.getvalue()==(d/name).read_text()
rows=[]
stats=defaultdict(Counter)
groups=['int','fp','compress','infra','web','media']
modes=['stock','persistent','all','transient','half','none']
for group in ['a','b']:
    for g in groups:
        ref=epochs(original[f'{group}_{g}_-1'])
        for m,name in enumerate(modes):
            log=data.pop(f'{group}_{g}_{m}')
            ep=epochs(log)
            if not m:assert ep==ref,(g,group)
            cycles,branches,misses,wrong_path=map(sum,zip(*ep[1:]))
            tag,=re.findall(r'^SC ([\d ]+)$',log,re.M)
            mode,n,changes,fix,harm,wrong,eligible,stable,kept,pending=map(int,tag.split())
            assert mode==m and n==branches and wrong==misses and changes==fix+harm
            assert eligible>=stable and eligible>=kept and stable<=fix
            if m==1:assert kept>=stable
            if m==2:assert kept==eligible
            if m==3:assert kept>=eligible-stable
            if m==5:assert not kept
            counts=Counter(cycles=cycles,branches=branches,misses=misses,wrong_path=wrong_path,
                           changes=changes,fix=fix,harm=harm,eligible=eligible,stable=stable,kept=kept,pending=pending)
            rows.append(dict(window=group,category=g,mode=name,**counts))
            stats[g,m].update(counts)
            stats['all',m].update(counts)
assert not data
save('runs.csv',rows)
def cost(g,m,p):
    c=stats[g,m]
    return c['cycles']+p*c['changes']
sums=[]
for g in [*groups,'all']:
    for m,name in enumerate(modes):
        sums.append(dict(category=g,mode=name,**stats[g,m],
                         **{'delta'+str(p):cost(g,m,p)-cost(g,0,p) for p in range(4)}))
save('summary.csv',sums)
a,b=stats['all',0],stats['all',1]
wins=sum(cost(g,1,2)<cost(g,0,2) for g in groups)
best=all(cost('all',1,2)<cost('all',m,2) for m in (0,2,3,4,5))
passed=b['changes']*100<=95*a['changes'] and b['misses']*1000<=1001*a['misses'] and best and wins>=4
print('72 predictor runs, all stock epochs match. Persistent votes',b['changes'],'vs',a['changes'],'misses',b['misses'],'vs',a['misses'],'wins',wins,'gate',passed)
