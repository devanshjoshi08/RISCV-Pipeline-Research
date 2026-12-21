"""Validate timing opportunities offline. With raw paths, also redo the join."""
import csv,tarfile,re,lzma,sys,subprocess,hashlib,tempfile,io
from collections import defaultdict,Counter
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[1]/'tc/cross'))
from run import manifest
groups=['old45','new9','eight','long']
meta={m['program']:(i,m) for i,g in enumerate(groups) for m in manifest(g)}
apps={r['program']:r for r in csv.DictReader((d.parent/'load/programs.csv').open()) if r['mode']=='full'}
assert len(apps)==len(meta)==68 and apps.keys()==meta.keys()
write=sys.argv[1:2]==['--write']
paths=list(map(Path,sys.argv[1+int(write):]))
assert len(paths)==5 or (not write and not paths)
header='program,n,pc,load,sel,wb,rn,other,ex,reg,avail\n'
with tarfile.open(d.parent/'load/captures.tar.xz') as tar:
    logs={f.name[:-4]:tar.extractfile(f).read() for f in tar}
def generate():
    work=paths[0]
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'join'
        subprocess.run(['c++','-std=c++17','-O2','-Wall','-Wextra','-Werror',d/'join.cc','-o',exe],check=True)
        out=[header]
        for p,(i,m) in meta.items():
            log=logs[p]
            assert (work/(p+'.log')).read_bytes()==re.sub(rb'^MISS .*\n',b'',log,flags=re.M),p
            miss=Path(tmp)/'miss'
            miss.write_bytes(b''.join(a+b' '+b+b'\n' for a,b in re.findall(rb'^MISS (\d+) (\d+) \d+$',log,re.M)))
            trace=paths[1+i]/(p+'.trace')
            assert hashlib.sha256(trace.read_bytes()).hexdigest()==m['trace_sha256']
            with trace.open('rb') as f:
                r=subprocess.run([exe,work/(p+'.bin'),miss],stdin=f,capture_output=True)
            assert r.returncode==0,(p,r.stderr)
            assert r.stderr.split()==[apps[p][k].encode() for k in ['instructions','eligible']]
            out.extend(p+','+s+'\n' for s in r.stdout.decode().splitlines())
        return ''.join(out)
file=d/'events.csv.xz'
if paths:
    raw=generate()
    if write:file.write_bytes(lzma.compress(raw.encode(),preset=3))
    else:assert raw==lzma.decompress(file.read_bytes()).decode()
pilot={}
with lzma.open(d.parent/'timeliness/events.csv.xz','rt') as f:
    for r in csv.DictReader(f):
        pilot[r['program'],int(r['n'])]=[int(r[k]) for k in header.strip().split(',')[1:-2]]
trained={'smaz','quadsort','tinyregex'}
rows=defaultdict(list)
with lzma.open(file,'rt') as f:
    assert next(f)==header
    for line in f:
        p,*vals=line.strip().split(',')
        rows[p].append(list(map(int,vals)))
out=io.StringIO()
fields='direct ge2 ge3 ge4 wb2 wb3 strict2 strict3 adj3 nonadj3 zero3 nonadjzero3 nonadjready3 dist4 dist5 dist5reg dist9'.split()
writer=csv.DictWriter(out,fieldnames=['group','program','instructions','errors']+fields+['passes'],lineterminator='\n')
writer.writeheader()
totals=defaultdict(Counter)
for p,m in apps.items():
    misses={int(i)+1:int(pc) for i,pc in re.findall(rb'^MISS (\d+) (\d+) \d+$',logs[p],re.M)}
    cnt=Counter()
    prev=0
    for v in rows.pop(p,[]):
        n,pc,load,sel,wb,rn,other,ex,reg,avail=v
        assert n>prev and misses.pop(n)==pc and 1<=n-load<=32 and 0<sel==wb-1 and wb<=ex and rn<ex
        assert reg<32 and avail in (0,1)
        prev=n
        if p in trained:assert pilot.pop((p,n))==v[:-2]
        gap=ex-max(sel,rn,other)
        bus=ex-max(wb,rn,other)
        strict=max(rn,other)<sel
        adj=n==load+1
        cnt.update(direct=1,ge2=gap>=2,ge3=gap>=3,ge4=gap>=4,wb2=bus>=2,wb3=bus>=3,
                   strict2=strict and gap>=2,strict3=strict and gap>=3,adj3=strict and gap>=3 and adj,
                   nonadj3=strict and gap>=3 and not adj,zero3=strict and gap>=3 and not reg,
                   nonadjzero3=strict and gap>=3 and not adj and not reg,
                   nonadjready3=strict and gap>=3 and not adj and avail,
                   dist4=strict and gap>=3 and n-load>3,dist5=strict and gap>=3 and n-load>4,
                   dist5reg=strict and gap>=3 and n-load>4 and reg!=0,dist9=strict and gap>=3 and n-load>8)
    assert cnt['direct']==int(m['eligible_errors']) and cnt['adj3']+cnt['nonadj3']==cnt['strict3']
    cnt.update(instructions=int(m['instructions']),errors=int(m['errors']))
    cnt.update(passes=cnt['nonadj3']*2000>=cnt['instructions'])
    writer.writerow(dict(program=p,group=m['group'],**{k:cnt[k] for k in fields+['instructions','errors','passes']}))
    totals['pilot' if p in trained else 'expansion'].update(cnt)
    totals['all'].update(cnt)
assert not rows and not pilot
dest=d/'programs.csv'
if write:dest.write_text(out.getvalue())
else:assert out.getvalue()==dest.read_text()
big=max((r for r in csv.DictReader(io.StringIO(out.getvalue())) if r['program'] not in trained),key=lambda r:int(r['nonadj3']))
exp=totals['expansion']
rate=(exp['nonadj3']-int(big['nonadj3']))*1000/(exp['instructions']-int(big['instructions']))
for k,c in totals.items():print(k,dict(c))
print('Expansion without',big['program'],rate,'per thousand. Gate',exp['passes']>=8 and rate>=0.25)
