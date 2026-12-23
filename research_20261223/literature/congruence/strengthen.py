"""Alternative necessary clauses from repeated possible alias definitions."""
from onehot import *
import struct,hashlib,lzma
regs=set(roots)|set(aliases)
class Unknown(Exception):pass

def need(x):
    if not x:raise Unknown

class Scan:
    def __init__(self,raw):
        self.raw=raw
        self.saved={}
    def at(self,n):
        if n not in self.saved:
            self.saved[n]=struct.unpack_from('<Q8B6Q',self.raw,64*n)
        return self.saved[n]
    def last(self,n,x):
        for m in range(n-1,max(-1,n-257),-1):
            if x in self.at(m)[3:5]:return m
        raise Unknown
    def possible(self,start,end,x):
        need(end-start<=256)
        out=set()
        for m in range(start,end):
            for t in self.at(m)[3:5]:
                if t not in regs:continue
                need(x!=t)
                if t in roots and x in roots:continue
                out.add((x,t))
        return out
    def writer(self,u,v,x):
        l,r=self.at(u),self.at(v)
        need(v-u<=256 and l[:9]==r[:9] and not any(l[9:]) and not any(r[9:]))
        need(l[1]==0 and l[3]==x and l[4] in (0,25))
        need(l[5] in regs and (not l[6]or l[6] in regs) and not(l[7]or l[8]))
        return int(l[4]==25)
    def explain(self,a,b,level=0):
        pending=[(a,b,level)]
        spans=[];risk=0;deep=0
        while pending:
            a,b,depth=pending.pop()
            need(depth<=4 and 0<b-a<=256 and self.at(a)[:9]==self.at(b)[:9])
            deep=max(deep,depth)
            for x in self.at(a)[5:9]:
                if not x:continue
                need(x in regs)
                if any(x in self.at(m)[3:5]for m in range(a,b)):
                    u=self.last(a,x);v=self.last(b,x)
                    risk|=self.writer(u,v,x)
                    spans.extend([(self.possible(u+1,a,x),None),(self.possible(v+1,b,x),None)])
                    pending.append((u,v,depth+1))
                else:
                    spans.append((self.possible(a,b,x),(a,b,x,depth)))
        return spans,risk,deep
    def alternatives(self,left,right,expected=None):
        spans,risk,deep=self.explain(left,right)
        allterms=set().union(*(s for s,_ in spans))
        if expected is not None:assert allterms==expected,(allterms,expected)
        for n,(terms,c) in enumerate(spans):
            if not c:continue
            a,b,x,depth=c
            for _,y in sorted(terms):
                if any(x in g and y in g for g in groups):continue
                if x in low and y in high or y in low and x in high:continue
                try:
                    u=self.last(a,y);v=self.last(b,y)
                    add=self.writer(u,v,y)
                    # The earlier Y definition may itself have been clobbered.
                    prior=self.possible(u+1,a,x)
                    body,extra,newdepth=self.explain(u,v,depth+1)
                except Unknown:continue
                # Only replace this occurrence. Retain support for other spans.
                clause=terms-{(x,y)}
                clause.update(prior)
                clause.update(*(s for s,_ in body))
                clause.update(*(s for k,(s,_)in enumerate(spans) if k!=n))
                if allterms<=clause:continue
                yield dict(mask=risk|extra|add,depth=max(deep,newdepth),links=' '.join(f'{s}.{t}'for s,t in sorted(clause)),
                           left=left,right=right,origin=f'{x}.{y}',earlier=u,later=v)

def pair():
    original=[];extra=[]
    for name in ('pair_seed','pair_swap'):
        scan=Scan((W/(name+'.bin')).read_bytes())
        spans,_,_=scan.explain(6,11)
        atoms=set().union(*(s for s,_ in spans))
        original.append(dict(links=' '.join(f'{s}.{t}'for s,t in sorted(atoms))))
        extra.extend(scan.alternatives(6,11))
    print('generated original',original,'=>',solve(original,True))
    sol=solve(original+extra,True)
    print('generated + support',extra,'=>',sol)
    assert sol=={29:10,38:7},sol

def compute():
    groups=collections.defaultdict(list)
    for r in csv.DictReader((W/'replay.csv').open()):groups[r['name']].append(r)
    count=added=0
    with open(W/'strengthen.csv','w')as f:
        out=csv.DictWriter(f,fieldnames='name sink mask depth links left right origin earlier later'.split(),lineterminator='\n')
        out.writeheader()
        for r in csv.DictReader((R/'inputs/spec17_prefix.csv').open()):
            case=r['file'].split('.champsimtrace')[0]
            sites=groups[case]
            if not sites:continue
            path=R/'scratch/traces/spec17'/r['subset']/(r['program']+'.xz')
            assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
            with lzma.open(path)as fp:raw=fp.read(64*(1+max(int(v['later'])for v in sites)))
            trace=Scan(raw)
            for site in sites:
                count+=1
                a,b=int(site['first']),int(site['later'])
                for rule in trace.alternatives(a,b,set(tags(site['links']))):
                    rule['mask']|=int(site['mask'])
                    out.writerow(dict(rule,name=case,sink=site['sink']))
                    added+=1
            f.flush()
    print('representatives',count,'new clauses',added,flush=True)

def study():
    original=list(csv.DictReader((W/'replay.csv').open()))
    extra=list(csv.DictReader((W/'strengthen.csv').open()))
    gold={int(r['id']):int(r['parent'])for r in csv.DictReader((R/'interactions/aliases/gpr.csv').open())}
    invalid=[r for r in extra if not any(gold[x]==gold[y]and not (x in low and y in high or y in low and x in high)for x,y in tags(r['links']))]
    assert not invalid,invalid[:3]
    for flag in (0,1,2,3):
        base=[r for r in original if not flag&int(r['mask'])]
        more=[r for r in extra if not flag&int(r['mask'])]
        a=solve(base,True);b=solve(base+more,True)
        print('scope',flag,'add',len(more),'base',len(a),'expanded',len(b),'new',output({k:v for k,v in b.items() if k not in a}),flush=True)
if __name__=='__main__':
    pair()
    if 'skip' not in sys.argv:compute()
    study()
