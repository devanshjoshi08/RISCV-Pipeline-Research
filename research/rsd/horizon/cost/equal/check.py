"""Verify per-block prefixes from the retained route masks and stock site counts."""
import csv,json,lzma,re,io,sys,hashlib
from pathlib import Path
from collections import Counter,defaultdict
assert __debug__
d=Path(__file__).resolve().parent
def load(path):return json.loads(lzma.decompress(path.read_bytes()))
ref=load(d.parent/'intervention.json.xz')
blocks=load(d.parent/'blocks.json.xz')
archive=d/'evidence.json.xz'
write=sys.argv[1:2]==['--write']
if write:
    folder=Path(sys.argv[2])
    logs={p.parent.name:p.read_text() for p in folder.glob('*/sim.log')}
    masks={}
    for key,(before,after,a,b) in json.loads((folder/'meta.json').read_text()).items():
        assert hashlib.sha256((folder/(key+'.schedule')).read_bytes()).hexdigest()==after
        x,y=bytes.fromhex(a),bytes.fromhex(b)
        assert len(x)==len(y) and all((u>>2)==(v>>2) for u,v in zip(x,y))
        masks[key]=[before,after,bytes((u&3)|((v&3)<<2) for u,v in zip(x,y)).hex()]
else:logs,masks=load(archive)
assert len(logs)==24 and len(masks)==12
def epochs(log):
    assert 'Read 2400000 instrs' in log
    rows=[tuple(map(int,[t.split()[i] for i in (0,1,2,4,5,10)])) for t in log.split('EPOCH       Instr')[1].splitlines()[1:8]]
    assert [a[:2] for a in rows]==[(i,400000 if i<6 else 0) for i in range(7)]
    return rows
def retain(name,table):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=table[0],lineterminator='\n')
    w.writeheader();w.writerows(table)
    if write:(d/name).write_text(s.getvalue())
    else:assert (d/name).read_text()==s.getvalue()
rows=[];totals=defaultdict(Counter);categories=set();num=affected=0
for r in csv.DictReader((d.parents[1]/'teacher/inputs.csv').open()):
    k,g=r['window'],r['category']
    categories.add(g)
    key=k+'_'+g
    src,dst,q=masks[key]
    code=bytes.fromhex(q);warm=int(r['warm']);n=len(code)
    assert not any(code[:warm]) and n-warm==int(r['measured']) and max(code)<=15
    base=epochs(ref[key+'_0'])
    assert base[0][3]==warm
    count=Counter()
    tables=blocks[key][2]
    assert len(tables)==(n-warm+4095)//4096
    for j,tab in enumerate(tables):
        b=warm+j*4096
        seq=code[b:b+4096]
        assert len(seq)==sum(t[4] for t in tab)
        pop={}
        for m in (1,2):
            chosen=sorted((x for x in tab if x[m]),key=lambda x:(-x[m],x[0]))[:16]
            pop[m]=min(512,sum(t[4] for t in chosen))
        num+=1;affected+=pop[1]!=pop[2]
        cap=min(pop.values())
        for m in (1,2):
            old=[i for i,v in enumerate(seq) if v&m]
            new=[i for i,v in enumerate(seq) if (v>>2)&m]
            assert len(old)==pop[m] and new==old[:cap]
            count[m]+=len(old)
        count[0]+=cap
        count[3]+=sum((v>>2)==3 for v in seq)
    assert (src==dst)==(count[1]==count[0]==count[2])
    for m,p in [(1,'count'),(2,'cost')]:
        label=key+'_'+str(m)
        obs=logs[label]
        prior=ref[label]
        def filt(log):
            line,=re.findall(r'^FILTER ([0-9 ]+)$',log,re.M)
            return tuple(map(int,line.split()))
        assert filt(prior)[:3]==(m,n,count[m])
        assert filt(obs)[:3]==(m,n,count[0])
        rerun=int(count[m]!=count[0])
        if not rerun:assert obs==prior
        ep=epochs(obs)
        assert ep[0]==base[0] and [z[3] for z in ep]==[z[3] for z in base]
        cycles,branches,misses,wp=map(sum,zip(*(z[2:] for z in ep[1:])))
        assert 0<=filt(obs)[3]<=count[0]
        val=Counter(cycles=cycles,branches=branches,misses=misses,wrong_path=wp,selected=count[0],
                    shared=count[3],forced=filt(obs)[3],removed=count[m]-count[0],rerun=rerun,tail=ep[-1][2])
        rows.append(dict(window=k,category=g,policy=p,**val))
        for group in [g,'all']+(['without_web'] if g!='web' else []):totals[group,p].update(val)
summary=[]
for g in sorted(categories)+['all','without_web']:
    a,b=totals[g,'count'],totals[g,'cost']
    delta=b['cycles']-a['cycles']
    assert a['selected']==b['selected']
    summary.append(dict(group=g,selected=a['selected'],shared=a['shared'],count_cycles=a['cycles'],cost_cycles=b['cycles'],
       delta=delta,percent=round(100*delta/a['cycles'],5),passing=int(delta*(-400)>=a['cycles']),
       count_misses=a['misses'],cost_misses=b['misses'],count_forced=a['forced'],cost_forced=b['forced'],without_tail=delta+a['tail']-b['tail']))
strict=sum(v['passing'] for v in summary[:-2])
gate=strict>=4 and all(v['passing'] for v in summary[-2:])
assert len(rows)==24 and len(categories)==6
retain('runs.csv',rows);retain('summary.csv',summary)
if write: archive.write_bytes(lzma.compress(json.dumps([logs,masks],sort_keys=True).encode(),preset=3))
print(num,'blocks,',affected,'unequal originally,',sum(r['rerun'] for r in rows),'fresh runs',strict,'categories pass, gate',gate)
