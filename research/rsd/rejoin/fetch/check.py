"""Archive and independently check per-mistake metadata from passive relinking."""
from pathlib import Path
import csv, io, sys, struct, json, hashlib, re, lzma, tarfile
from collections import Counter
assert __debug__
d=Path(__file__).resolve().parent
root=d.parents[1]
programs=list(csv.DictReader((root/'chains/rv/programs.csv').open()))
source=json.loads(lzma.decompress((root/'chains/rv/evidence.json.xz').read_bytes()))
with tarfile.open(root/'horizon/load/captures.tar.xz') as t:
    refs={f.name[:-4]:t.extractfile(f).read() for f in t}
assert len(programs)==len(refs)==len(source)==68
write=sys.argv[1:2]==['--write']
archive=d/'records.json.xz'
packed={} if write else json.loads(lzma.decompress(archive.read_bytes()))
format=struct.Struct('<HHBBBHHH')
fields='instructions cycles errors selected simultaneous renamed killed valid common any_common target pair buffered eligible conflict previous next subsequent clean timed ready_ticks credit'.split()
def retain(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    if write:(d/name).write_text(s.getvalue())
    assert (d/name).read_text()==s.getvalue()
def sha(data):return hashlib.sha256(data).hexdigest()
def build(folder,p,log):
    assert (folder/(p+'.log')).read_bytes()==re.sub(rb'^MISS .*\n',b'',log,flags=re.M)
    raw=(folder/(p+'.out')).read_bytes()
    header,*events=raw.splitlines()
    assert header.startswith(b'H ')
    block=bytearray()
    ids=bytearray()
    for r in events:
        n,pc,dest,b,taken,killed,valid,common,hit,pair,buf,eligible,rn,earliest,replay,simult,prev,other=map(int,r.split())
        ids.extend(struct.pack('<3I',n,pc,b))
        bits=(taken,hit,pair,buf,eligible,simult,prev,other&1,other>>1)
        assert all(i in (0,1) for i in bits)
        flags=sum(v<<j for j,v in enumerate(bits))
        block.extend(format.pack(dest,flags,killed,valid,common,rn,earliest,replay))
    return [list(map(int,header.split()[1:])),sha(ids),sha(raw),block.hex()]
def row(g,p,t):
    return dict(group=g,program=p,**{k:t[k] for k in fields},
                per_cycle_percent=round(t['credit']*100/t['cycles'],6),
                passes=int(t['credit']*500>=t['cycles']))
rows=[]
for item in programs:
    p=item['program']
    ref=refs[p]
    if write:packed[p]=build(Path(sys.argv[2]),p,ref)
    meta,index,raw_digest,hexdata=packed[p]
    inst,cycles,errors,selected,simult,renamed=meta
    assert inst==int(item['instructions']) and errors==int(item['errors'])
    assert cycles==int(re.search(rb'OBS cycles=(\d+)',ref).group(1))
    assert selected>=errors and renamed>=inst and len(raw_digest)==64
    keyed=bytearray()
    t=Counter(dict(zip(fields,meta)))
    misses=re.findall(rb'^MISS (\d+) (\d+) (\d+)$',ref,re.M)
    assert errors==len(misses)
    events=format.iter_unpack(bytes.fromhex(hexdata))
    timing=source[p][2].splitlines()
    for miss,prior,obs in zip(misses,timing,events,strict=True):
        ordinal,pc,ret=map(int,miss)
        gap=int(prior.split(',')[1])
        b=ret-gap+1
        keyed.extend(struct.pack('<3I',ordinal+1,pc,b))
        dest,flags,killed,valid,common,rn,early,replay=obs
        taken,hit,pair,buf,eligible,compete,prev,other,adj=[flags>>j&1 for j in range(9)]
        assert flags<512 and dest%4==0 and (taken or dest==pc+4)
        assert valid<=killed<=63 and common<=min(8,valid)
        assert eligible<=min(pair,buf) and max(pair,buf)<=hit<=common and 2*pair<=common
        assert rn>=1 and b+rn<=cycles and (not early or 4<=early<=rn+1)
        assert adj<=other and replay<=rn
        clean=bool(eligible and not(compete or prev or other))
        timed=bool(clean and early and early+2<=rn)
        lead=rn-early if timed else 0
        t.update(killed=killed,valid=valid,common=common,any_common=int(bool(common)),
                 target=hit,pair=pair,buffered=buf,eligible=eligible,conflict=compete,
                 previous=prev,next=adj,subsequent=other,clean=clean,timed=timed,
                 ready_ticks=lead,credit=min(3,lead))
    assert sha(keyed)==index,p
    rows.append(row(item['group'],p,t))
assert len(packed)==68
if write:archive.write_bytes(lzma.compress(json.dumps(packed,sort_keys=True).encode(),preset=3))
retain('programs.csv',rows)
top=max(rows,key=lambda r:r['credit'])['program']
summary=[]
for group in ['old45','new9','eight','long','all','without_'+top]:
    members=[r for r in rows if group in ('all',r['group']) or (group.startswith('without_') and r['program']!=top)]
    t=Counter()
    for r in members:t.update({k:r[k] for k in fields})
    total=row(group,'TOTAL',t)
    total['passes']=sum(r['passes'] for r in members)
    summary.append(total)
retain('summary.csv',summary)
allset,omit=summary[-2:]
ok=allset['credit']*400>=allset['cycles'] and allset['passes']>=6 and sum(r['passes']>0 for r in summary[:4])>=2 and omit['credit']*1000>=omit['cycles']
print('Pooled credit',allset['credit'],'/',allset['cycles'],'qualifiers',allset['passes'],'top',top,'advance',ok)
