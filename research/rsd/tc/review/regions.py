"""Exact rational check of averages, ties, omissions and E28 overlap."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import median
import csv, hashlib, struct, sys

root=Path(__file__).resolve().parent.parent/'regions'
if not __debug__: raise SystemExit('assertions required')


def rows(f):
    with (root/f).open() as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mean(seq):
    return Q(sum(seq),len(seq))


def program(name):
    return name.split('-')[0]


full={}
fresh={}
old=0
raw=set()
br=set()
sources=set()
for tag,source,prev,n in [('earliest','../../champ','spec',20),('latest','../../e28','late',18),
                          ('middle','.',None,57)]:
    data=rows(tag+'.csv')
    manifest={r['program']:r for r in rows(source+'/manifest.csv')}
    inputs={r['program']:r for r in rows(source+'/sources.csv')}
    assert len(manifest)==n and manifest.keys()==inputs.keys()
    for k,r in manifest.items():
        assert int(r['collisions'])==0
        raw.add(r['raw_sha256'])
        br.add(r['br_sha256'])
        sources.add(inputs[k]['file'])
        if not prev and len(sys.argv)>1:
            directory=Path(sys.argv[1])
            f=directory/'branches'/(k+'.br')
            assert digest(f)==r['br_sha256']
            assert digest(directory/'data'/(k+'.xz'))==inputs[k]['sha256']
            warm=last=0
            for pc,i,y in struct.iter_unpack('<IIB',f.read_bytes()):
                assert pc%4==0 and y<=1 and last<i<=3000000
                last=i
                warm+=i<=500000
            assert warm==int(r['warmup']) and f.stat().st_size==9*int(r['conditionals'])
    expected=set(product(manifest,[4096,8128,16192],[0,16],[30,31,32,35,37,38,39,40,41]))
    for r in data:
        ident=r['program']
        b,t,m,count=(int(r[k]) for k in ('bits','delay','mode','count'))
        expected.remove((ident,b,t,m))
        assert count==int(manifest[ident]['conditionals'])-int(manifest[ident]['warmup'])
        name=inputs[ident]['file']
        for a in ('tage','loop'):
            z=int(r[a])
            assert 0<=z<=count
            key=name,b,t,a[0]+str(m)
            full[key]=z
            if not prev:fresh[key]=z
    assert not expected
    if prev:
        legacy=rows('../../e28/'+prev+'-cap.csv')
        assert [r for r in data if int(r['mode'])<38]==legacy
        old+=2*len(legacy)
assert len(raw)==len(br)==len(sources)==95 and old==2280
print('PASS distinct_raw=95 distinct_branches=95 legacy_error_counts=2280 full_counts=%d' % len(full))
if len(sys.argv)>1:print('PASS 57 XZ and branch hashes, branch PC, ordinals, directions and warm counts')
seen=set()
checks=rows('summary.csv')
for r in checks:
    b,t=int(r['bits']),int(r['delay'])
    x,y=r['candidate'],r['reference']
    ident=(r['set'],b,t,x,y)
    assert ident not in seen
    seen.add(ident)
    d=fresh if r['set']=='unseen' else full
    names={name for name,*_ in d}
    errors=sum(d[name,b,t,x] for name in names)
    savings=defaultdict(list)
    for name in names:savings[program(name)].append(d[name,b,t,x]-d[name,b,t,y])
    delta=sum(map(sum,savings.values()))
    apps=sorted((mean(v)/2500,p) for p,v in savings.items())
    vals=[v for v,_ in apps]
    a,ties,z=sum(v<0 for v in vals),vals.count(0),sum(v>0 for v in vals)
    assert (len(names),len(vals),errors,delta,a,ties,z)==tuple(int(r[k]) for k in
        ('regions','applications','errors','delta_errors','wins','ties','losses'))
    for key,value in zip(('region_delta_mpki','program_delta_mpki','median_mpki','omit_min_mpki','omit_max_mpki'),
                         (Q(delta,2500*len(names)),mean(vals),median(vals),mean(vals[:-1]),mean(vals[1:]))):
        assert abs(Q(r[key])-value)<=Q(1,20000000),(ident,key,r[key],value)
    if x=='t38' and r['set']=='unseen' and (y=='t30' or b==4096 and y in ('t31','t39','l30')):
        print('%s %s vs %s total=%+d W/T/L=%d/%d/%d mean=%+.6f drop1=%+.6f drop2=%+.6f top2=%s,%s' %
            (b,t,y,delta,a,ties,z,mean(vals),mean(vals[1:]),mean(vals[2:]),apps[0][1],apps[1][1]))
assert len(seen)==2*3*2*23
print('PASS summary_rows=%d' % len(seen))
