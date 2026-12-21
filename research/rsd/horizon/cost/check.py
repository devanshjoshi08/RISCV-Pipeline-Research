"""Generate sufficient statistics, or replay every ranking from archived block counts."""
import csv,json,lzma,io,struct,hashlib,sys
from pathlib import Path
from collections import Counter,defaultdict
d=Path(__file__).resolve().parent
teacher=d.parent/'teacher'
timer='--execute' in sys.argv
if timer:sys.argv.remove('--execute')
prefix='execute_' if timer else ''
write=sys.argv[1:2]==['--write']
paths=list(map(Path,sys.argv[1+int(write):]))
assert len(paths) in (0,2) and (not write or paths)
def load(f):return json.loads(lzma.decompress(f.read_bytes()))
logs=load(d.parent/'overrides/logs.json.xz')
cache=d/(prefix+'blocks.json.xz')
stats={} if paths else load(cache)
def generate(m,log):
    k,g=m['window'],m['category']
    key=k+'_'+g
    source=paths[0]/key/'labels.bin'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==m['sha256']
    work=paths[1]/key
    assert (work/'sim.log').read_text()==log
    actual=iter((work/'duration.txt').read_text().splitlines())
    warm=int(m['warm'])
    pc_order={}
    pcs=[]
    ticks=[]
    mistakes=[]
    unmatched=0
    extra=0
    for i,(seq,pc,t,ex,p,y) in enumerate(struct.iter_unpack('<6Q',source.read_bytes())):
        pcs.append(pc)
        ticks.append(t)
        if p==y:continue
        sid,site,cost=map(int,next(actual).split())
        assert seq==sid and pc==site and cost>0
        if not ex:assert i<warm
        if ex:
            assert cost>=ex-t
            if i>=warm:
                unmatched+=cost!=ex-t
                extra+=cost-(ex-t)
        if timer:
            assert ex>t
            cost=ex-t
        mistakes.append((i,pc,t+cost,cost))
    assert next(actual,None) is None
    pc_order={pc:i for i,pc in enumerate(sorted(set(pcs)))}
    blocks=[]
    lo=0
    for start in range(warm,len(pcs),4096):
        stop=min(len(pcs),start+4096)
        prev=start-16384
        assert prev>=0
        table=defaultdict(lambda:[0]*6)
        for pc,n in Counter(pcs[start:stop]).items():table[pc][3]=n
        while lo<len(mistakes) and mistakes[lo][0]<prev:lo+=1
        j=lo
        while j<len(mistakes) and mistakes[j][0]<stop:
            i,pc,ready,cost=mistakes[j]
            j+=1
            a=table[pc]
            if i<start:
                if ready<ticks[start]:
                    a[0]+=1;a[1]+=cost;a[2]+=min(64,cost)
            else:
                a[4]+=1;a[5]+=cost
        blocks.append([[pc_order[p],*a] for p,a in sorted(table.items())])
    return [unmatched,extra,blocks]
def save(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    if write:(d/name).write_text(s.getvalue())
    else:assert s.getvalue()==(d/name).read_text()
rows=[]
sums=defaultdict(Counter)
modes={'count':1,'cost':2,'clipped':3,'oracle':6}
for m in csv.DictReader((teacher/'inputs.csv').open()):
    k,g=m['window'],m['category']
    key=k+'_'+g
    log=logs[key+'_0']
    if paths:stats[key]=generate(m,log)
    mismatch,excess,blocks=stats[key]
    totals=defaultdict(Counter)
    for i,block in enumerate(blocks):
        assert len({r[0] for r in block})==len(block)
        assert all(min(r)>=0 and r[1]<=r[3]<=min(r[2],64*r[1]) and r[4]>=r[5] and r[5]<=r[6] for r in block)
        n,err,cycles=[sum(r[j] for r in block) for j in [4,5,6]]
        assert n==min(4096,int(m['measured'])-i*4096)
        for cap in [4,16]:
            for name,col in modes.items():
                rank=sorted([r for r in block if r[col]],key=lambda x:(-x[col],x[0]))[:cap]
                touched,hit,duration=[sum(r[j] for r in rank) for j in [4,5,6]]
                totals[cap,name].update(blocks=1,branches=n,misses=err,cycles=cycles,selected=len(rank),
                                        accesses=touched,covered=hit,duration=duration)
    ep=log.split('EPOCH       Instr')[1].splitlines()[2:8]
    expected=[sum(int(line.split()[c]) for line in ep) for c in (4,5,10)]
    if timer:expected[2]-=excess
    for (cap,name),a in totals.items():
        assert [a[c] for c in ['branches','misses','cycles']]==expected
        assert a['duration']<=totals[cap,'oracle']['duration']
        rows.append(dict(window=k,category=g,sites=cap,policy=name,**a,extended=mismatch,extra_ticks=excess))
        for tag in ([g,'all'] if g=='web' else [g,'all','without_web']):sums[tag,cap,name].update(a)
if write:cache.write_bytes(lzma.compress(json.dumps(stats,separators=(',',':')).encode(),preset=3))
elif paths:assert load(cache)==stats
save(prefix+'runs.csv',rows)
out=[]
for (g,c,p),a in sums.items():
    delta=a['duration']-sums[g,c,'count']['duration']
    out.append(dict(group=g,sites=c,policy=p,**a,extra=delta,pass5=int(delta*100>=5*sums[g,c,'count']['duration'])))
save(prefix+'summary.csv',out)
for c in [4,16]:
    scores={r['group']:r for r in out if r['sites']==c and r['policy']=='cost'}
    wins=sum(r['pass5'] for k,r in scores.items() if k not in ['all','without_web'])
    print('slots',c,'categories',wins,'pooled',scores['all']['extra'],'no web',scores['without_web']['extra'],
          'gate',bool(wins>=4 and scores['all']['pass5'] and scores['without_web']['pass5']))
