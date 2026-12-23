"""Choose systematic bits for bounded XOR depth. Z3 is optional outside this search."""
from algebra import matrix,apply,W
from itertools import combinations
import csv,sys
import z3
def bits(v):
    while v:
        x=v&-v;yield x.bit_length()-1;v-=x
def equations(n,budget):
    rows=matrix(n,W)
    # Each row of H(W) is the XOR of exactly two physical P bits.
    # Choices with the same or greater helper set are redundant for feasibility.
    options=[{1<<i:0} for i in range(n)]
    for r in range(1,budget//2+1):
        for terms in combinations(range(len(rows)),r):
            op=sum(1<<x for x in terms)
            val=apply(rows,op)
            if val.bit_count()-1+2*r>budget:continue
            for i in bits(val):
                need=val^(1<<i)
                opts=options[i]
                if any((need&v)==v for v in opts):continue
                for v in list(opts):
                    if v&need==need:del opts[v]
                opts[need]=op
    return options
def solve(n,budget):
    choices=equations(n,budget)
    v=z3.Bools(' '.join('raw'+str(i) for i in range(n)))
    s=z3.Solver();s.set(timeout=6000)
    for options in choices:
        s.add(z3.Or([z3.And([v[i] for i in bits(c)]) for c in options]))
    lo=max(0,n-48)-1;hi=n;best=(1<<n)-1
    while lo+1<hi:
        k=(lo+hi)//2
        s.push();s.add(z3.AtMost(*v,k));a=s.check()
        if a==z3.sat:
            m=s.model()
            best=sum(1<<j for j,w in enumerate(v)if z3.is_true(m.eval(w,model_completion=True)))
            hi=best.bit_count()
        elif a==z3.unsat:lo=k
        else:
            s.pop();break
        s.pop()
    rows=matrix(n,W)
    witnesses=[];cost=[]
    for i,opts in enumerate(choices):
        size,raw,pm=min((v.bit_count()+p.bit_count()*2,v,p) for v,p in opts.items()if v&best==v)
        assert (raw^apply(rows,pm))==1<<i and size<=budget
        witnesses.append((raw,pm));cost.append(size)
    return [n,budget,lo+1,hi,format(best,'x'),max(cost),round(sum(cost)/n,2)],witnesses
if __name__=='__main__':
    w=csv.writer(sys.stdout)
    w.writerow('n max_xors lower upper mask worst mean'.split());sys.stdout.flush()
    for k in (8,7,9,10,6):
        for depth in [4,6,8]:
            out,data=solve(k*5,depth);w.writerow(out);sys.stdout.flush()
