"""Independent exact rational test, no third-party model or sampler imported.

Enumerate the first three ordinary data tokens of an active speculative window.
Collapse all initially drawn unused labels to one zero-support class. This is
valid because none of these labels can be accepted and their identity does not
enter this fixture's conditional probabilities.
"""
from collections import Counter
from itertools import product
from functools import cache
from fractions import Fraction as F
from math import prod
import csv
import sys


def law(x):
    return F(x),1-x,F(0)


def target(history,noise):
    if not history:
        return law(1-noise)
    if len(history)==1:
        return law(noise if history[0]==0 else 1-noise)
    return law(F(1,4) if history[0]==0 else F(3,4))


def direct(noise):
    out=Counter({():F(1)})
    for i in range(3):
        out=Counter({h+(x,):w*p for h,w in out.items()
                     for x,p in enumerate(target(h,noise)) if p})
    return out


@cache
def verify(proposal,p,policy):
    # Entries encode (weight, updated token, stored distribution, rejected).
    if proposal is None:
        return [(w,y,p,False) for y,w in enumerate(p) if w]
    x,q=proposal
    assert q[x]>0
    a=min(F(1),p[x]/q[x])
    arms=[]
    if a:
        arms.append((a,x,q if policy=='old_on_accept' else p,False))
    if a<1:
        residual=[max(0,v-u)for v,u in zip(p,q)]
        den=sum(residual)
        assert den>0
        arms.extend(((1-a)*w/den,y,p,True)for y,w in enumerate(residual)if w)
    assert sum(a[0]for a in arms)==1
    return arms


def run(width,labels,noise,policy):
    # Width includes the position with no draft, sampled from the model.
    # The active input is a preceding committed token plus width-1 drafts.
    assert width>=2 and labels>=2
    random_slots=[(w,(x,tuple(F(j==x)for j in range(3))))
                  for x,w in enumerate([F(1,labels),F(1,labels),F(labels-2,labels)]) if w]
    frontier=Counter({((),(),None):F(1)})
    terminal=Counter()
    conditional=Counter()
    for wave in range(3):
        later=Counter()
        for (hist,recycled,first_draft),mass in frontier.items():
            m=min(width,3-len(hist))
            unfilled=min(width-1,m)-len(recycled)
            assert unfilled>=0
            for fill in product(random_slots,repeat=unfilled):
                panel=recycled+tuple(z[1]for z in fill)
                base=mass*prod(a[0]for a in fill)
                old=tuple(z[0]for z in panel)
                first=old[0] if first_draft is None else first_draft
                candidates=[]
                for j in range(m):
                    d=panel[j] if j<len(panel) else None
                    candidates.append(verify(d,target(hist+old[:j],noise),policy))
                for choices in product(*candidates):
                    mass2=base*prod(c[0]for c in choices)
                    commit=next((j+1 for j,c in enumerate(choices) if c[3]),m)
                    h=hist+tuple(c[1]for c in choices[:commit])
                    if len(h)==3:
                        terminal[h]+=mass2
                        conditional[first,h]+=mass2
                    else:
                        carry=tuple((c[1],c[2])for c in choices[commit:])
                        if policy=='redraw':carry=()
                        later[h,carry,first]+=mass2
        frontier=later
    assert not frontier and sum(terminal.values())==1
    oracle=direct(noise)
    tv=sum(abs(terminal[h]-oracle[h])for h in set(oracle)|set(terminal))/2
    z=sum(v for h,v in terminal.items() if h[-1]==0)
    target0=sum(v for h,v in oracle.items() if h[-1]==0)
    def given(wrong):
        kept=[(h,v)for (x,h),v in conditional.items() if (x!=0)==wrong]
        return sum(v for h,v in kept if h[-1]==0)/sum(v for h,v in kept)
    return tv,z,target0,given(False),given(True)


def main():
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('width,labels,noise,policy,tv,out3zero,true3zero,given_first_0,given_first_other'.split(','))
    for w,j in [(2,2),(3,2),(4,2),(32,2),(32,8192)]:
        for eps in [F(0),F(1,8)]:
            for policy in ['old_on_accept','current_on_accept','redraw']:
                tv,z,p,a,b=run(w,j,eps,policy)
                if policy!='old_on_accept' or w==2:assert not tv
                elif eps==0:
                    assert a==F(1,4)
                    assert b==(F(1,12) if w==3 else F(1,12)+F(7,96*j))
                    assert tv==p-z==(1-F(1,j))*(p-b)
                out.writerow([w,j,eps,policy,tv,z,p,a,b])


if __name__=='__main__':main()
