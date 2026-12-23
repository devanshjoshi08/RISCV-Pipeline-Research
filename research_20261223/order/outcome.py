import csv,math,sys
from pathlib import Path
from collections import defaultdict
from statistics import mean,stdev,median
D=Path(__file__).resolve().parent
def gate(rows,t,j):
    a=rows[t+j]
    q=(1/50257 if t==0 else (1.-.0001)*float(a['past'+str(j+1)])+.0001/50257)
    return q/float(a['p'])
def simulate(rows,k,block):
    # Survival on an entire P path. Each fixed episode of width K commits
    # min(K,1+accepted) marks and has no bonus. The cached prestate for the
    # next start t is exactly state t-1 along this same trajectory.
    n=len(rows)
    start=[0.]*(n+1);start[0]=1.
    states=survivors=ret=0.
    for t in range(n):
        width=min(n-t,k)
        a=1.;z=1.
        states+=start[t]*width
        for j in range(width):
            b=a
            r=gate(rows,t,j)
            if block:
                z*=r;a=min(a,z)
            else:a*=min(1.,r)
            survivors+=start[t]*a
            m=start[t]*(b if j==width-1 else b-a)
            start[t+j+1]+=m
            ret+=m*(j+1)
    assert abs(start[n]-1)<1e-8 and abs(ret-n)<1e-8
    return sum(start[:-1]),states,survivors
def times():
    group=defaultdict(list)
    for r in csv.DictReader((D/'cost32-exact.csv').open()):
        group[r['type'],int(r['n']),int(r['rows'])].append(float(r['ms']))
    return {k:median(v)for k,v in group.items()}
def run():
    m=times()
    head=lambda k:m['head',256,k]
    out=csv.writer((D/'output.csv').open('w'));out.writerow(['n','lane','depth','rule','events','waves','real_states','survivors','terminal','speed2K','speedSerial','speedFull','speedSquare'])
    for n in [64,128]:
        by=defaultdict(list)
        for r in csv.DictReader((D/f'p{n}.csv').open()):
            assert int(r['t'])==len(by[int(r['lane'])])
            by[int(r['lane'])].append(r)
        assert len(by)==8
        print('n K mode calls states per_call additional_accept_fraction approx_speed_2K serial full square')
        for k in [1,2,4,6,8]:
            for rule in ['step','block']:
                group=[]
                for lane,rows in by.items():
                    h=len(rows)
                    assert h==int(rows[0]['events'])
                    cutoff=n-(16 if n==64 else 32)-h
                    b=m['body',n,k];direct=m['body',n,1]+head(1)
                    terminal=m['body',n,1]+head(cutoff)if cutoff else 0.
                    calls,st,hit=simulate(rows,k,rule=='block')
                    def rate(over):
                        return (direct*h+terminal)/((b+over)*calls+terminal)
                    ratios=[rate(v)for v in (head(2*k),2*head(k),head(k)+head(n),head(k*(k+1)))]
                    out.writerow([n,lane,k,rule,h,calls,st,hit,cutoff,*ratios])
                    group.append([calls,st,h/calls,hit/st,*ratios])
                print(n,k,rule,*['%.3f'%mean(col)for col in zip(*group)])
if __name__=='__main__':run()
