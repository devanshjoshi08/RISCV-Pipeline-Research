"""Reconcile every owning branch with independent speculation logs. Optionally check ROM and future PC masks."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,io,struct,sys,tarfile
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
rsd=here.parents[1]
programs=['smaz','quadsort','tinyregex']
args=[Path(a).resolve() for a in sys.argv[1:] if a!='--emit']
assert len(args)<=1
digest=lambda b:hashlib.sha256(b).hexdigest()
manifest={r['program']:r for r in csv.DictReader((rsd/'tc/cross/apps/manifest.csv').open())}
def read(path):
    with tarfile.open(path) as archive:
        return {e.name[:-4]:archive.extractfile(e).read().splitlines() for e in archive if e.name[:-4] in programs}
def rows(path,table):
    buf=io.StringIO()
    w=csv.DictWriter(buf,table[0],lineterminator='\n')
    w.writeheader()
    w.writerows(table)
    if '--emit' in sys.argv:path.write_text(buf.getvalue())
    else:assert buf.getvalue()==path.read_text()
def nums(line):return tuple(map(int,line.split()[1:]))
refs=read(rsd/'horizon/speculation/observations.tar.xz')
observed=read(here/'census.tar.xz')
details=[];totals=[]
for p in programs:
    retired=int(manifest[p]['instructions'])
    if args:
        trace=(args[0]/(p+'.trace')).read_bytes()
        hexdata=(args[0]/(p+'.hex')).read_bytes()
        assert digest(trace)==manifest[p]['trace_sha256'] and len(trace)==retired*24
        assert digest(hexdata)==manifest[p]['hex_sha256']
        rom=b''.join(bytes.fromhex(s)[::-1] for s in hexdata.decode().splitlines())
        assert len(rom)==65536
    old=refs.pop(p)
    new=observed.pop(p)
    assert [x for x in old if not x.startswith((b'W ',b'E ',b'D ',b'TOTAL '))]==[x for x in new if not x.startswith((b'M ',b'A ',b'AUD '))]
    misses=[nums(x) for x in old if x.startswith(b'D ')]
    redirects={}
    for a,b in zip((x for x in old if x.startswith(b'W ')),(x for x in old if x.startswith(b'E ')),strict=True):
        commit,killed,*_=nums(a)
        tick,pc,cause,*_=nums(b)
        assert tick not in redirects
        redirects[tick]=pc,cause,commit,killed
    selected,lost,errors,valid,kept,skipped,cond=next(nums(x) for x in new if x.startswith(b'AUD '))
    assert selected==len(redirects) and not skipped and cond==int(manifest[p]['conditional'])
    assert errors==len(misses)==sum(bool(e[2]) for e in redirects.values())
    assert lost==sum(bool(e[3]) for e in redirects.values())
    lines=iter(x for x in new if x.startswith((b'M ',b'A ')))
    stats=defaultdict(Counter);hits=defaultdict(set);firsts=defaultdict(set)
    killed=0
    by_kind={19:'imm',51:'reg',55:'lui',23:'auipc'}
    for miss in misses:
        head=next(lines);assert head.startswith(b'M ')
        n,pc,ret,tick,cause,dead,count=nums(head)
        assert (n,pc,ret)==miss and redirects[tick]==(pc,cause,ret,0)
        assert cause in (1,2) and 0<=count<=dead<=63 and tick<ret
        killed+=dead
        if args:
            addr,inst,_,_,_,flags=struct.unpack_from('<6I',trace,n*24)
            assert (addr,inst&127,flags&1)==(pc,99,1)
            future=defaultdict(int)
            for j in range(min(32,retired-n-1)):
                target,word=struct.unpack_from('<2I',trace,(n+1+j)*24)
                future[target,word]|=1<<j
        gap=0
        for _ in range(count):
            line=next(lines);assert line.startswith(b'A ')
            prev=gap
            gap,target,word,age,port,mask=nums(line)
            assert prev<gap<=dead and port in (0,1,2) and 0<=age<tick and target%4==0 and target<65536
            assert ((word>>7)&31)!=0 and 0<=mask<1<<min(32,retired-n-1)
            if args:
                assert struct.unpack_from('<I',rom,target)[0]==word
                assert mask==future[target,word]
            k=by_kind[word&127]
            for typ in ([k,'op'] if k in ('reg','imm') else [k]):
                for bound in (0,1):
                    if age<bound:continue
                    for h in (16,32):
                        key=typ,bound,h
                        z=stats[key];m=mask&((1<<h)-1)
                        z['completed']+=1
                        z['lane'+str(port)]+=1
                        if m:
                            z['matched']+=1
                            z['repeated']+=int(m.bit_count()>1)
                            hits[key].add(n);firsts[key].add(n+(m&-m).bit_length())
    assert next(lines,None) is None
    totals.append(dict(program=p,retired=retired,conditional=cond,selected=selected,superseded=lost,
            misses=errors,killed=killed,all_alu_wb=valid,retired_alu=kept))
    for k in ('op','reg','imm','lui','auipc'):
        for b in (1,0):
            for h in (16,32):
                key=k,b,h
                z=stats[key]
                assert z['completed']==sum(z['lane'+str(i)] for i in range(3))
                details.append(dict(program=p,kind=k,min_lead=b,horizon=h,completed=z['completed'],
                      lane0=z['lane0'],lane1=z['lane1'],lane2=z['lane2'],matched=z['matched'],
                      multiple_future=z['repeated'],misses_with_match=len(hits[key]),distinct_first=len(firsts[key])))
    print(totals[-1])
    print(*(a for a in details if a['program']==p and a['kind']=='op' and a['horizon']==32),sep='\n')
assert not refs and not observed
rows(here/'branches.csv',totals)
rows(here/'summary.csv',details)
