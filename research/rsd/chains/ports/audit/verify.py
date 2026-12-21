"""Independent index and score checks. Run with timing root to regenerate counters."""
import csv, json, lzma, hashlib, sys, os, resource, tempfile, subprocess
from collections import Counter, defaultdict
from pathlib import Path
assert __debug__ and sys.byteorder=='little'
d=Path(__file__).resolve().parent
base=d.parent
archive=d/'observed.json'
def read(f):return list(csv.DictReader(f.open()))
def sha(f):
    h=hashlib.sha256()
    with f.open('rb') as z:
        for x in iter(lambda:z.read(1<<20),b''):h.update(x)
    return h.hexdigest()
def run(root):
    result={}
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        exe=Path(tmp)/'replay'
        subprocess.run(['c++','-O3','-Wall','-Wextra','-Werror','-std=c++17',d/'replay.cc','-o',exe],
                       check=True,env=dict(os.environ,TMPDIR=tmp))
        for group,sub in [('pilot2','portsA'),('reserved2','portsB')]:
            records=json.loads(lzma.decompress((base.parent/group/'observations.json.xz').read_bytes()))
            for w,z in records.items():
                f=root/sub/w
                logs=[f/(key+'.bin') for key in ('timing','probe','updates')]
                assert (f/'sim.log').read_bytes()==z['log'].encode()
                assert sha(logs[0])==z['sha']
                counters=subprocess.check_output([exe,*logs],text=True).splitlines()
                result[w]=[*[sha(u) for u in logs[1:]],[list(map(int,line.split())) for line in counters]]
                print(w,*result[w][2][0][-4:],flush=True)
    return result
if len(sys.argv)>1:
    result=run(Path(sys.argv[-1]).resolve())
    if sys.argv[1]=='--write':
        archive.write_text(json.dumps(result,sort_keys=True,indent=None)+'\n')
    else:assert result==json.loads(archive.read_text())
res=json.loads(archive.read_text())
x=read(base/'updates.csv')
y=read(base/'results.csv')
assert len(res)==len(x)==18 and len(y)==180
scores={}
groups=defaultdict(Counter)
total=Counter()
for r in x:
    w=r['window']
    codes=res[w][2]
    assert list(map(int,list(r.values())[1:]))==codes[0][:10]
    total.update(dict(zip(('multi','ordered_multi','tag_ambiguous','uncertain'),codes[0][10:],strict=True)))
    total['updates']+=int(r['updates'])
    total['all_cond']+=int(r['all_cond'])
    for j,m in enumerate(('1','4')):
        for i,k in enumerate(('blocked','strong','weak','medium','ideal')):
            a,b,c,e=codes[2+6*j+i]
            scores[w,m,k]=[int(r['conditional']),int(r['errors']),*codes[1+6*j],a,b,c,e,a-b,c-e]
for row in y:
    p,w,m,k,*vals=row.values()
    assert scores.pop((w,m,k))==list(map(int,vals))
    for g in ('total',w[2:]):
        groups[p,g,m,k].update({a:int(b) for a,b in list(row.items())[4:]})
assert not scores
for r in read(base/'summary.csv'):
    p,g,m,k,*vals=r.values()
    assert list(map(int,vals))==list(groups[p,g,m,k].values())
for r in read(base/'decisions.csv'):
    p,m,*vals=r.values()
    a,b=(groups[p,'total',m,k] for k in ['blocked','strong'])
    extra=a['delta']
    recovered=extra-b['delta']
    wins=sum(groups[p,g,m,'strong']['delta']<groups[p,g,m,'blocked']['delta'] for g in ('compress','fp','infra','int','media','web'))
    ok=int(extra*200>=a['errors'] and 2*recovered>=extra and wins>=4)
    assert list(map(int,vals))==[a['errors'],extra,recovered,wins,ok]
    print(p,m,'parts',extra,'additional mistakes,',recovered,'recovered,',wins,'categories, passes',bool(ok))
print(dict(total))
