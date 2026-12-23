from build_warm import F,out,sha
from pathlib import Path
from random import Random
import argparse,csv,hashlib
def records(tag,case,k):
    p=out/tag/(case+'_'+k+'.map')
    with p.open()as f:
        values=[tuple(map(int,z.strip().split(',')))for z in f]
    d={r[:2]:r[2]for r in values}
    assert len(d)==len(set(d.values()))==len(values)
    assert min(d.values())==0 and max(d.values())<(1<<24)
    return values
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='frames_nat')
    p.add_argument('--case',default='tango')
    p.add_argument('--pair',nargs=2,default=['010','110'])
    p.add_argument('--create',action='store_true')
    p.add_argument('--extra',nargs='*',default=[])
    a=p.parse_args()
    x,y=[records(a.tag,a.case,k)for k in a.pair]
    prefix=next((i for i,(r,s)in enumerate(zip(x,y))if r[:3]!=s[:3]),min(len(x),len(y)))
    with (F/(a.tag+'_'+a.case+'_compare.csv')).open('w')as f:
        print('phase,type,shared_prefix,n_a,n_b,a_only,b_only,different_on_common,extra_a,extra_b,shaA,shaB',file=f)
        for warm in [True,False]:
            for kind in ('data','table'):
                u,v=[[r for r in t if (not warm or r[4]) and ((r[0]==0)==(kind=='data'))]for t in [x,y]]
                m,n=[{r[:2]:r[2]for r in z}for z in (u,v)]
                def check(z):return hashlib.sha256(str(sorted(z.items())).encode()).hexdigest()
                row=['fast'if warm else 'end',kind,prefix,len(m),len(n),len(m.keys()-n.keys()),len(n.keys()-m.keys()),sum(m[k]!=n[k]for k in m.keys()&n.keys()),sum(t[6]for t in u),sum(t[6]for t in v),check(m),check(n)]
                print(*row,sep=',',file=f);print(*row[:-2])
    if a.create:
        allkeys={r[:2] for r in x+y}
        for tag in a.extra:
            for k in a.pair:allkeys.update(r[:2]for r in records(tag,a.case,k))
        for side,rows in zip('ab',[x,y]):
            target=out/(a.tag+'_'+side);target.mkdir(exist_ok=True)
            d={r[:2]:r[2]for r in rows};used=set(d.values())
            rng=Random(193)
            for k in sorted(allkeys-d.keys()):
                f=rng.randrange(256,1<<24)
                while f in used:f=rng.randrange(256,1<<24)
                used.add(f);d[k]=f
            path=target/(a.case+'.map')
            with path.open('w')as f:
                for k,v in sorted(d.items()):print(*k,v,file=f)
            print(side,len(d),sha(path))
if __name__=='__main__':main()
