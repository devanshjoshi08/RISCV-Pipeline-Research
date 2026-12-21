"""Check deposited results or run the event replay on the raw capture."""
import sys,csv,io,lzma,json,hashlib,subprocess,tempfile
from pathlib import Path
from collections import Counter,defaultdict
d=Path(__file__).resolve().parent
ref=d.parents[1]/'tc/cbp'
stock=json.loads(lzma.decompress((ref/'logs.json.xz').read_bytes()))
cols='lag index policy count wrong early pending disagreements errors corrected harmed'.split()
names=['slow','outcome','once','twice','weak','strong']
def save(file,rows):
    out=io.StringIO()
    w=csv.DictWriter(out,rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    if write:(d/file).write_text(out.getvalue())
    else:assert out.getvalue()==(d/file).read_text(),file
write=sys.argv[1:2]==['--write']
paths=sys.argv[1+int(write):]
assert len(paths)<=1 and (not write or paths)
head=[]
rows=[]
by=defaultdict(Counter)
if not paths:
    known={(r['window'],r['category']):r for r in csv.DictReader((d/'inputs.csv').open())}
    prev=iter(csv.DictReader((d/'runs.csv').open()))
cases=[r for r in csv.DictReader((ref/'results.csv').open()) if r['mode']=='-1']
assert len(cases)==12
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'test'
    if paths:subprocess.run(['c++','-std=c++17','-O3','-Wall','-Werror',d/'replay.cc','-o',exe],check=True)
    for case in cases:
        k,g=case['group'],case['category']
        log=stock[k+'_'+g+'_-1']
        warm=int(log.split('EPOCH       Instr')[1].splitlines()[1].split()[4])
        if paths:
            folder=Path(paths[0])/(k+'_'+g)
            assert (folder/'sim.log').read_text()==log
            file=folder/'labels.bin'
            digest=hashlib.sha256(file.read_bytes()).hexdigest()
            assert file.stat().st_size==48*(warm+int(case['branches']))
            with file.open('rb') as f:
                raw=iter(subprocess.check_output([exe,str(warm)],stdin=f,text=True).splitlines())
        else:digest=known[k,g]['sha256']
        head.append(dict(window=k,category=g,warm=warm,measured=case['branches'],sha256=digest))
        for lag in [1,2,4]:
            for h in [0,1]:
                for m in range(6):
                    if paths:result=list(map(int,next(raw).split(',')))
                    else:
                        old=next(prev)
                        result=[int(old[c]) for c in cols]
                    assert result[:3]==[lag,h,m] and len(result)==len(cols)
                    cnt=Counter(dict(zip(cols[3:],result[3:])))
                    assert all(v>=0 for v in cnt.values()) and cnt['count']==int(case['branches']) and cnt['wrong']==int(case['misses'])
                    assert cnt['disagreements']==cnt['corrected']+cnt['harmed']
                    assert cnt['errors']==cnt['wrong']+cnt['corrected']-cnt['harmed']
                    if m==0:primary=result[3:7]
                    assert result[3:7]==primary
                    rows.append(dict(window=k,category=g,lag=lag,index=h,policy=m,**cnt))
                    for category in ['all',g]:by[category,lag,h,m].update(cnt)
        if paths:assert next(raw,None) is None
save('inputs.csv',head)
save('runs.csv',rows)
sums=[]
groups=sorted({r['category'] for r in cases})
for (g,t,h,m),cnt in by.items():
    base=by[g,t,h,0]
    sums.append(dict(category=g,lag=t,index=h,policy=names[m],**cnt,
                     extra=cnt['disagreements']-base['disagreements'],
                     extra_errors=cnt['errors']-base['errors']))
save('summary.csv',sums)
for h in [0,1]:
    score=lambda m,g='all':by[g,2,h,m]['disagreements']
    wins=sum(score(4,g)<score(0,g) for g in groups)
    ok=score(4)*100<=99*min(score(0),score(1)) and score(4)<min(score(2),score(3)) and wins>=4
    print('index',h,'slow outcome once twice weak strong',*[score(m) for m in range(6)],'wins',wins,'gate',ok)
