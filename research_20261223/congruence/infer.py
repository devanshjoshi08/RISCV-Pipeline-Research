"""Infer possible parent-ID assignments without using an answer key. Check after solving."""
from run import R,D,W,csv,sys
from collections import defaultdict,Counter
import re
sys.path.insert(0,str(W/'lib'))
import z3 as z
wide=set(range(3,19))
low=set(range(27,39,3))|set(range(46,53,2))|set(range(59,83,3))
high=set(range(28,39,3))
word=set(range(29,39,3))|set(range(39,43))|set(range(60,83,3))
dword=set(range(45,52,2))|set(range(53,57))|set(range(61,83,3))
banks=[low,high,word,dword]
unknown=sorted(set.union(*banks))
assert [len(x)for x in banks]==[16,4,16,16] and len(unknown)==52
def decode(t):
    return tuple(tuple(map(int,v.split('.')))for v in t.split())
def read(which):
    out=[]
    for name in which:
        for r in csv.DictReader((D/(name+'_sets.csv')).open()):
            r['atoms']=decode(r['links']);out.append(r)
    return out
def incompatible(x,y):
    return x in low and y in high or y in low and x in high
def simplify(rows,classes):
    forms={}
    for r in rows:
        # For a fixed read and write class all nonempty intersections
        # reduce to equality of roots. Direction matters only for the shape.
        s=frozenset(tuple(sorted((x,y)))for x,y in r['atoms']if not classes or not incompatible(x,y))
        forms.setdefault(s,[]).append(r)
    kept=[]
    for a in sorted(forms,key=lambda x:(len(x),sorted(x))):
        if not any(t<=a for t in kept):kept.append(a)
    return kept,forms
def infer(rows,classes):
    kept,forms=simplify(rows,classes)
    P={x:z.BitVecVal(x-3,4)for x in wide}
    P.update({x:z.BitVec('p'+str(x),4)for x in unknown})
    solver=z.SolverFor('QF_BV')
    if classes:
        for distinct in banks:solver.add(z.Distinct([P[x]for x in sorted(distinct)]))
    for i,a in enumerate(kept):
        clause=z.Or([P[x]==P[y]for x,y in sorted(a)])
        solver.add(clause)
    if solver.check()!=z.sat:
        return None,len(kept),forms
    init=solver.model()
    solution={}
    # Compute the exact backbone by an alternative-assignment challenge.
    for k in unknown:
        y=init.eval(P[k],model_completion=True)
        trial=solver.check(P[k]!=y)
        assert trial in (z.sat,z.unsat)
        if trial==z.unsat:solution[k]=y.as_long()+3
    return solution,len(kept),forms
def evaluate():
    modes=['pilot'] if 'pilot'in sys.argv else ['pilot','other']
    panel=read(modes)
    scopes=['pilot']if len(modes)==1 else ['graph','spec','first','pool','test']
    reports=[]
    for scope in scopes:
        if scope=='pilot':rows=panel
        elif scope=='first':rows=[r for r in panel if r['suite']=='spec']
        elif scope=='pool':rows=panel
        elif scope=='test':rows=[r for r in panel if r['suite']!='spec'and r['suite']!='graph']
        else:rows=[r for r in panel if (r['suite']=='graph')==(scope=='graph')]
        if not rows:continue
        for classes in (False,True):
            for depth in (0,4):
                data=[r for r in rows if int(r['depth'])<=depth]
                sol,n,forms=infer(data,classes)
                reports.append((scope,classes,depth,data,sol,n,forms))
    # Read the external key only after every inference request is finished.
    source=(R/'interactions/aliases/gpr.hh').read_text()
    true={int(k):int(v)for k,v in re.findall(r'case (\d+):return \{(\d+),',source)}
    assert set(true)==set(unknown)
    wrong=[]
    def valid(r):
        return any(not incompatible(x,y)and true.get(x,x)==true.get(y,y)for x,y in r['atoms'])
    print('scope,classes,depth,witness_dynamic,distinct,irredundant,forced,wrong_roots,unsupported_dynamic,assignments')
    for scope,classes,depth,data,sol,n,forms in reports:
        bad=[r for r in data if not valid(r)]
        if sol is None:assign='UNSAT';count=err=-1
        else:
            count=len(sol);err=sum(true[k]!=v for k,v in sol.items())
            assign=' '.join(str(x)+'='+str(sol[x])for x in sorted(sol))
        print(scope,int(classes),depth,sum(int(r['count'])for r in data),len(forms),n,count,err,sum(int(r['count'])for r in bad),assign,sep=',')
    for r in panel:
        if not valid(r):wrong.append(r)
    if wrong:
        print('unsupported',len(wrong),file=sys.stderr)
        for r in wrong[:10]:print(r['name'],r['pc'],r['count'],r['depth'],r['links'][:80],file=sys.stderr)
if __name__=='__main__':evaluate()
