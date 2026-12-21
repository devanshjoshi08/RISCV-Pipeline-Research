"""Aggregate once within each benchmark before giving programs equal weights."""
import csv,sys,statistics as st
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('enable checks')
def load(f):
    with (root/(f+'.csv')).open() as stream:return list(csv.DictReader(stream))
def pair(r):return int(r['tage']),int(r['loop'])
def key(r):return r['program'],int(r['bits']),int(r['delay']),int(r['mode'])
man={r['program']:r for r in load('manifest')}
assert len(man)==57 and all(int(r['collisions'])==0 for r in man.values())
files={r['file'] for f in ['sources','../../champ/sources','../../e28/sources'] for r in load(f)}
assert len(files)==95 and {r['program'] for r in load('sources')}==man.keys()
def base(p):return p.split('-')[0]
def read(task,n,old):
    rows=load(task)
    d={key(r):pair(r) for r in rows}
    assert len(d)==len(rows)==n*54
    if old:
        refs=load('../../e28/'+old+'-cap')
        assert len(refs)==n*30
        assert [r for r in rows if int(r['mode'])<38]==refs
    for r in rows:
        if not old:
            ref=man[r['program']]
            assert int(r['count'])==int(ref['conditionals'])-int(ref['warmup'])
        assert 0<=min(pair(r))<=max(pair(r))<=int(r['count'])
    return d
around=read('middle',57,None)
first=read('earliest',20,'spec')
last=read('latest',18,'late')
all95=around.copy()
for d,label in [(first,'first'),(last,'last')]:
    all95.update({(p+'-'+label,b,l,m):v for (p,b,l,m),v in d.items()})
assert len(all95)==95*54
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('set bits delay candidate reference regions applications errors delta_errors region_delta_mpki program_delta_mpki wins ties losses median_mpki omit_min_mpki omit_max_mpki'.split())
def view(dataset,data,regions):
    programs=sorted({base(k) for k in regions})
    for b in (4096,8128,16192):
        for delay in (0,16):
            def counts(v):
                return {r:data[r,b,delay,int(v[1:])][v[0]=='l'] for r in regions}
            arms=[f'{p}{i}' for p in ('t','l') for i in (30,31,32,35,37,38,39,40,41)]
            for x in arms:
                for y in (['t30','t31','t35','t39','l30','l38'] if x=='t38' else ['t30','l30'] if x=='l38' else ['t30']):
                    if x==y:continue
                    a,c=counts(x),counts(y)
                    diff=defaultdict(list)
                    for r in regions:diff[base(r)].append((a[r]-c[r])/2500)
                    avg=[st.mean(diff[p]) for p in programs]
                    omit=[st.mean(avg[:i]+avg[i+1:]) for i in range(len(avg))]
                    delta=sum(a.values())-sum(c.values())
                    f=lambda n:f'{n:+.7f}'
                    w.writerow([dataset,b,delay,x,y,len(a),len(avg),sum(a.values()),delta,
                        f(delta/2500/len(a)),f(st.mean(avg)),sum(t<0 for t in avg),avg.count(0),sum(t>0 for t in avg),
                        f(st.median(avg)),f(min(omit)),f(max(omit))])
view('unseen',around,sorted(man))
view('all',all95,sorted({k[0] for k in all95}))
