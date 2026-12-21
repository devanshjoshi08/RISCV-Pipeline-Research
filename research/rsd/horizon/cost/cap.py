from pathlib import Path
from collections import Counter,defaultdict
import sys,json,lzma,hashlib,csv,io,struct
d=Path(__file__).resolve().parent
blocks=json.loads(lzma.decompress((d/'blocks.json.xz').read_bytes()))
write=sys.argv[1:2]==['--write']
paths=list(map(Path,sys.argv[1+int(write):]))
assert len(paths) in [0,2] and (not write or paths)
ref={(r['window'],r['category'],int(r['sites']),r['policy']):r for r in csv.DictReader((d/'runs.csv').open())}
def save(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,rows[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    if write:(d/name).write_text(s.getvalue())
    else:assert s.getvalue()==(d/name).read_text()
def trace(m):
    key=m['window']+'_'+m['category']
    f=paths[0]/key/'labels.bin'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
    ids=iter((paths[1]/key/'duration.txt').read_text().splitlines())
    raw=[]
    for seq,pc,t,x,p,y in struct.iter_unpack('<6Q',f.read_bytes()):
        gap=0
        if p!=y:
            ident,addr,gap=map(int,next(ids).split())
            assert seq==ident and addr==pc
        raw.append((pc,gap))
    assert next(ids,None) is None
    order={p:i for i,p in enumerate(sorted({v[0] for v in raw}))}
    return [(order[pc],gap) for pc,gap in raw[int(m['warm']):]]
cache=d/'caps.json.xz'
memo={} if paths else json.loads(lzma.decompress(cache.read_bytes()))
sums=defaultdict(Counter)
rows=[]
for m in csv.DictReader((d.parent/'teacher/inputs.csv').open()):
    k,g=m['window'],m['category']
    key=k+'_'+g
    if paths:events=trace(m)
    for slots in [4,16]:
        a=Counter()
        for i,tab in enumerate(blocks[key][2]):
            pick=lambda j:{r[0] for r in sorted((r for r in tab if r[j]),key=lambda r:(-r[j],r[0]))[:slots]}
            counts,costs=pick(1),pick(2)
            overlap=counts&costs
            cs,ds=[sum(r[4] for r in tab if r[0] in subset) for subset in (counts,costs)]
            same=min(cs,ds)
            a['sampled']+=same
            for name,subset in [('shared',overlap),('count_only',counts-overlap),('cost_only',costs-overlap)]:
                a[name]+=sum(r[6] for r in tab if r[0] in subset)
            for name,subset,size in [('count',counts,cs),('cost',costs,ds)]:
                ck=f'{key}_{slots}_{i}_{name}'
                if paths:
                    seq=[gap for pc,gap in events[i*4096:(i+1)*4096] if pc in subset]
                    assert len(seq)==size
                    memo[ck]=[sum(seq[:n]) for n in (512,1024,4096)]
                one,two,alltime=memo[ck]
                assert 0<=one<=two<=alltime==sum(r[6] for r in tab if r[0] in subset)
                a[name+'_sample']+=alltime*same/max(1,size)
                for limit,val in zip([512,1024,4096],[one,two,alltime]):
                    if size<=limit:assert val==alltime
                    a[name+'_n'+str(limit)]+=min(size,limit)
                    a[name+'_t'+str(limit)]+=val
        for name in ['count','cost']:
            baseline=ref[k,g,slots,name]
            assert int(baseline['accesses'])==a[name+'_n4096']
            assert int(baseline['duration'])==a[name+'_t4096']==a['shared']+a[name+'_only']
        rows.append(dict(window=k,category=g,sites=slots,**a))
        for tag in [g,'all']+(['without_web'] if g!='web' else []):sums[tag,slots].update(a)
if write:cache.write_bytes(lzma.compress(json.dumps(memo,sort_keys=True).encode()))
elif paths:assert memo==json.loads(lzma.decompress(cache.read_bytes()))
def tidy(a):return {k:(round(v,4) if isinstance(v,float) else v) for k,v in a.items()}
save('capped.csv',[tidy(r) for r in rows])
save('caps_summary.csv',[dict(group=g,sites=c,**tidy(a)) for (g,c),a in sums.items()])
for c in [4,16]:
    r=sums['all',c]
    print(c,'equal sample difference',round(r['cost_sample']-r['count_sample'],2))
