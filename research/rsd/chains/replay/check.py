"""Default offline checks. Optional scratch directory replays every emitted record."""
import argparse, collections, csv, hashlib, json, lzma, struct, subprocess, tempfile
from pathlib import Path
if not __debug__: raise RuntimeError("Run with assertions")
d=Path(__file__).resolve().parent
m=d.parent/'modern'
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('scratch',type=Path,nargs='?')
ap.add_argument('--reference',type=Path,help='directory of uninstrumented a_int retirement run')
ap.add_argument('--emit',action='store_true',help='generate summaries from live and reference outputs')
a=ap.parse_args()
if a.emit: assert a.scratch and a.reference
def digest(x): return hashlib.sha256(x).hexdigest()
def check(name,value):
    text=json.dumps(value,sort_keys=True,indent=2)+'\n'
    if a.emit: (d/name).write_text(text)
    assert (d/name).read_text()==text, name
with tempfile.TemporaryDirectory() as tmp:
    test=Path(tmp)/'unit'
    subprocess.run(['c++','-O2','-std=c++17','-Wall','-Wextra','-Werror',d/'unit.cc','-o',test],check=True)
    subprocess.run([test],check=True)
with (m/'training.csv').open() as f:
    refs={r['window']:r for r in csv.DictReader(f) if r['mode']=='retire'}
assert len(refs)==18
identity=json.loads((m/'identity.json').read_text())
ledger={}
for w,r in refs.items():
    issued,n,pending,peak=identity['retire_'+w]
    assert [issued,n,pending,peak]==[int(r[s]) for s in ('issued','trained','pending','peak')]
    assert issued==n+pending and 0<=pending<=peak
    ledger[w]=dict(peak=peak,packed=164*peak,bias_only=151*peak,
                   ordered=114*peak+45,ordered_narrow=114*peak+40)
check('ledger.json',ledger)
base=json.loads(lzma.decompress((m/'retire.json.xz').read_bytes()))['a_int']
assert base['sha']==refs['a_int']['sha256']
issued,n,pending,peak=identity['retire_a_int']
pins={'timing.bin':base['sha'],'identity.txt':digest(f'{issued} {n} {pending} {peak}\n'.encode()),
      'sim.log':digest(base['log'].encode())}
def live(path):
    for file,sha in pins.items():
        assert digest((path/file).read_bytes())==sha,file
        if a.reference: assert (path/file).read_bytes()==(a.reference/file).read_bytes(),file
    b=(path/'audit.bin').read_bytes()
    assert len(b)==n*64
    audit=iter(struct.iter_unpack('<8Q',b))
    def word(bits): return sum(bit<<i for i,bit in enumerate(bits))
    # Independent lists of newest-first history bits. No shared replay code.
    mod=collections.deque([0]*16,maxlen=16)
    tage=collections.deque([0]*13,maxlen=13)
    imli=0
    by_tick=collections.Counter()
    arrivals=collections.Counter()
    attempts=collections.Counter()
    by_class=collections.Counter()
    first=last=backlog=prev=wait=delay=seen=0
    timing=(path/'timing.bin').read_bytes()
    cutoff=struct.unpack_from('<Q',timing,len(timing)-24)[0]>>32
    retire=0
    for i,(pc,flags,_,_,t,_,_) in enumerate(struct.iter_unpack('<7Q',timing)):
        retire=max(retire,t&0xffffffff)
        if (flags>>32)&255!=3: continue
        seen+=1
        arrivals[t>>32]+=1
        if retire>cutoff: continue
        seq,tick,saved_pc,meta,mod_addr,bias_addr,imli_addr,tage_addr=next(audit)
        assert (i,retire,pc)==(seq,tick,saved_pc) and 0<=meta<16
        y,forward,tage_vote,attempt=((meta>>j)&1 for j in range(4))
        assert y==(flags>>52)&1
        k=pc ^ ((pc*32)%(1<<64)) ^ (pc//4096) ^ (pc//524288) ^ (pc//(1<<44))
        folded=word(mod)
        assert (mod_addr,bias_addr,imli_addr,tage_addr)==(
            k ^ folded ^ (folded>>13),k,k^imli,k^word(tage))
        if not k%7: mod.appendleft(y)
        if forward: imli=0 if y else (imli+1)%65536
        tage.appendleft(tage_vote)
        by_class[str(meta)]+=1
        by_tick[tick]+=1
        if attempt: attempts[tick]+=1
        # Fixed arrival schedule. A single ideal record lane can start at this tick.
        prev=max(prev,tick)
        wait+=int(prev>tick)
        delay=max(delay,prev-tick)
        backlog=max(backlog,prev-tick+1)
        prev+=1
        if not first:first=tick
        last=tick
    assert seen==issued and sum(by_tick.values())==n and next(audit,None) is None
    # Aggregate traffic only, no PCs, identities, addresses or outcomes.
    bins=b''.join(struct.pack('<IHH',tick,arrivals[tick],by_tick[tick])
                  for tick in sorted(arrivals.keys()|by_tick.keys()))
    if a.emit: (d/'bursts.xz').write_bytes(lzma.compress(bins,preset=5))
    assert bins==lzma.decompress((d/'bursts.xz').read_bytes())
    def hist(c):return {str(k):v for k,v in collections.Counter(c.values()).items()}
    return dict(reference=pins,audit_sha256=digest(b),bursts_sha256=digest(bins),callbacks=n,attempts=sum(attempts.values()),
                compared=4*n,first_tick=first,last_tick=last,last_fetch=cutoff,
                inputs=by_class,bursts=hist(by_tick),attempt_bursts=hist(attempts),
                single_lane=dict(max_delay=delay,max_including_service=backlog,delayed=wait))
r=live(a.scratch) if a.scratch else json.loads((d/'result.json').read_text())
assert r['reference']==pins and r['callbacks']==n and r['compared']==4*n
assert r['first_tick']<=r['last_tick']<=r['last_fetch']
assert sum(r['inputs'].values())==n
assert sum(v for k,v in r['inputs'].items() if int(k)&8)==r['attempts']
for field,total in [('bursts',n),('attempt_bursts',r['attempts'])]:
    assert sum(int(k)*v for k,v in r[field].items())==total
assert r['single_lane']['max_including_service']==1+r['single_lane']['max_delay']
assert r['single_lane']['max_including_service']>=max(map(int,r['bursts']))
assert n-sum(r['bursts'].values())<=r['single_lane']['delayed']<=n
check('result.json',r)
traffic=lzma.decompress((d/'bursts.xz').read_bytes())
assert digest(traffic)==r['bursts_sha256']
ticks=list(struct.iter_unpack('<IHH',traffic))
assert {str(k):v for k,v in collections.Counter(x for _,_,x in ticks if x).items()}==r['bursts']
assert sum(f for _,f,_ in ticks)==issued
# Every record stays live from fetch until replay, retirements before same-tick fetch.
pressure={}
for width in [1,2,4,8,16,1024]:
    last=-1
    remain=waiting=held=high=lag=count=0
    for tick,new,retired in ticks:
        assert tick>last and (new or retired)
        # Service outstanding records on intervening ticks. Same-tick arrivals
        # are eligible after all earlier entries and before new predictions.
        waiting=max(0,waiting-width*(tick-last-1))
        assert remain>=retired
        remain+=new-retired
        count+=max(0,retired-max(0,width-waiting))
        waiting+=retired
        if waiting:lag=max(lag,(waiting-1)//width)
        waiting=max(0,waiting-width)
        high=max(high,remain+waiting)
        held=max(held,waiting)
        last=tick
    assert remain==pending
    if width==1024:assert high==peak and lag==count==0
    if width==1:assert (lag,count)==(r['single_lane']['max_delay'],r['single_lane']['delayed'])
    pressure[str(width)]=dict(delayed=count,max_delay=lag,queued_after_service=held,
        peak=high,packed=164*high,ordered=114*high+45)
check('pressure.json',pressure)
print('a_int',r['callbacks'],'callbacks,',r['compared'],'addresses, peak',peak,
      'record ledger',ledger['a_int'],'single-lane diagnostic',r['single_lane'])
