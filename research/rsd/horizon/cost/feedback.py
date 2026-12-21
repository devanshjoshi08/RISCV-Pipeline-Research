from collections import Counter,defaultdict
from pathlib import Path
import csv,sys,io,lzma,json,re
d=Path(__file__).resolve().parent
def read(p):return json.loads(lzma.decompress(p.read_bytes()))
stock=read(d.parents[1]/'tc/cbp/logs.json.xz')
file=d/'intervention.json.xz'
write=sys.argv[1:2]==['--write']
paths=sys.argv[1+int(write):]
assert len(paths)<=1 and (not write or paths)
if paths:
    logs={p.parent.name:p.read_text() for p in Path(paths[0]).glob('*/sim.log')}
    assert len(logs)==36
    if write:file.write_bytes(lzma.compress(json.dumps(logs,sort_keys=True).encode()))
else:logs=read(file)
def save(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    if write:(d/name).write_text(s.getvalue())
    else:assert (d/name).read_text()==s.getvalue()
def get(log):
    assert 'Read 2400000 instrs' in log
    ep=log.split('EPOCH       Instr')[1].splitlines()[1:8]
    values=[]
    for i,s in enumerate(ep):
        r=s.split()
        assert int(r[0])==i and int(r[1])==(400000 if i<6 else 0)
        values.append(tuple(int(r[k]) for k in (2,4,5,10)))
    assert len(values)==7
    return values
totals=defaultdict(Counter)
rows=[]
for r in csv.DictReader((d/'capped.csv').open()):
    if r['sites']!='16':continue
    k,g=r['window'],r['category']
    name=k+'_'+g+'_'
    ref=stock[name+'-1']
    for policy,p in enumerate(['stock','count','cost']):
        log=logs.pop(name+str(policy))
        line,=re.findall(r'^FILTER ([0-9 ]+)\n',log,re.M)
        tag,n,hit,fixed=map(int,line.split())
        assert tag==policy and 0<=fixed<=hit
        if not policy:
            assert hit==0 and re.sub(r'^FILTER [0-9 ]+\n','',log,flags=re.M)==ref
        else:assert hit==int(r[p+'_n512'])
        ep=get(log)
        assert ep[0]==get(ref)[0] and n==sum(e[1] for e in ep)
        cycles,branches,misses,wrong_path=map(sum,zip(*ep[1:]))
        a=Counter(cycles=cycles,branches=branches,misses=misses,wrong_path=wrong_path,selected=hit,forced=fixed)
        rows.append(dict(window=k,category=g,policy=p,**a))
        for group in [g,'all']+(['without_web'] if g!='web' else []):totals[group,p].update(a)
assert not logs
save('feedback.csv',rows)
sums=[]
for (g,p),a in totals.items():
    base=totals[g,'count']['cycles']
    delta=a['cycles']-base
    sums.append(dict(group=g,policy=p,**a,delta=delta,percent=round(100*delta/base,5),pass025=int(-delta*400>=base)))
save('feedback_summary.csv',sums)
r={a['group']:a for a in sums if a['policy']=='cost'}
wins=sum(a['delta']<0 for k,a in r.items() if k not in ['all','without_web'])
strict=sum(a['pass025'] for k,a in r.items() if k not in ['all','without_web'])
print('Categories faster',wins,'at threshold',strict,'pooled',r['all']['percent'],'without web',r['without_web']['percent'],'gate',bool(r['all']['pass025'] and r['without_web']['pass025'] and strict>=4))
