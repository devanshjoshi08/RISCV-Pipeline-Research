"""Separate Boolean encoding for a consistency audit of emitted clauses."""
import csv,sys,pathlib,collections,itertools,functools
D=pathlib.Path(__file__).resolve().parent
R=D.parents[1]
W=D.parent/'.work/congruence'
W.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(R/'scratch/congruence/lib'))
import z3 as z
roots=tuple(range(3,19))
low=(27,30,33,36,46,48,50,52,59,62,65,68,71,74,77,80)
high=(28,31,34,37)
word=(29,32,35,38,39,40,41,42,60,63,66,69,72,75,78,81)
dword=(45,47,49,51,53,54,55,56,61,64,67,70,73,76,79,82)
groups=[low,high,word,dword]
aliases=sorted(itertools.chain.from_iterable(groups))
assert len(set(aliases))==len(aliases)==52

def spec():
    return [dict(r,mask='0')for tag in ['pilot','other']for r in csv.DictReader((R/'congruence'/(tag+'_sets.csv')).open()) if r['suite'] not in ('graph','gtrace','server')]

def tags(s):
    return tuple(tuple(map(int,v.split('.')))for v in s.split())
def solve(rows,shape):
    table={t:{r:z.Bool(f't{t}_r{r}')for r in roots}for t in aliases}
    s=z.SolverFor('QF_FD')
    for t in aliases:
        s.add(z.PbEq([(b,1)for b in table[t].values()],1))
    if shape:
        for g in groups:
            for r in roots:
                s.add(z.AtMost(*[table[t][r]for t in g],1))
    @functools.lru_cache(None)
    def pair(x,y):
        if x>y:return pair(y,x)
        if x==y:return True
        if x in roots:return False if y in roots else table[y][x]
        if shape:
            if any(x in g and y in g for g in groups):return False
            if x in low and y in high or y in low and x in high:return False
        return z.Or(*(z.And(table[x][r],table[y][r])for r in roots))
    for relation in sorted(set(tags(row['links'])for row in rows)):
        parts=[pair(*p)for p in relation]
        if not any(p is True for p in parts):s.add(z.Or(*[p for p in parts if p is not False]))
    assert s.check()==z.sat
    m=s.model()
    witness={t:next(r for r in roots if z.is_true(m.eval(table[t][r])))for t in aliases}
    fixed={}
    # Repeated SAT witnesses can discharge many unforced variables in one solve.
    candidates=dict(witness)
    while candidates:
        t=next(iter(candidates))
        v=s.check(z.Not(table[t][witness[t]]))
        assert v in (z.sat,z.unsat)
        if v==z.unsat:fixed[t]=candidates.pop(t)
        else:
            model=s.model()
            for token,r in list(candidates.items()):
                if z.is_false(model.eval(table[token][r])):del candidates[token]
            assert t not in candidates
    return fixed
def output(s):return ' '.join(str(k)+'='+str(s[k])for k in sorted(s))
def baseline():
    data=spec()
    sums=[r for r in csv.DictReader((R/'congruence/summary.csv').open())if r['scope']=='spec']
    print('shape,depth,rows,events,forced,assignments')
    for q in sums:
        depth=int(q['depth'])
        shape=int(q['classes'])
        rows=[r for r in data if int(r['depth'])<=depth]
        sol=solve(rows,shape)
        count=sum(int(r['count'])for r in rows)
        print(shape,depth,len(rows),count,len(sol),output(sol),sep=',',flush=True)
        assert count==int(q['witness_dynamic'])
        assert output(sol)==q['assignments']
if __name__=='__main__':baseline()
