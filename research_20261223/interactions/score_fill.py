import csv,collections,statistics,sys
def data(path):
 agg=collections.defaultdict(collections.Counter)
 prog=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
    s=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
    policy=r['mode'];agg[policy].update(s);prog[r['program']][policy]=s
 return agg,prog
def report(path,detail=True):
 agg,prog=data(path)
 print(path,len(prog),'prefixes')
 v=agg['broadcast']
 keys='loads stores forward split conditional brmiss hit late alloc twelve llc dram allocwr linegroups demand multi fan over2 over3 dupb athead laterolder oldgroups joinaddr joinbranch joinhead natural direct joinchain addr branch chaingroup useful'.split()
 print(' '.join(k+'='+str(round(1000*v[k]/v['roi'],3)) for k in keys))
 print('mode cost_vs_broadcast_mean% median% pooled% age_advantage% deferKI waitKI olderwaitKI addrwaitKI branchwaitKI')
 for k,v in agg.items():
    dx=[100*(r[k]['cycles']/r['broadcast']['cycles']-1) for r in prog.values()]
    base='bage' if k.startswith('b') and k!='broadcast' else 'age'+k[-1] if k[-1] in '123' and not k.startswith('chunk') else 'age1' if k.startswith('chunk') or k=='broadcast' else 'age3'
    gain=statistics.mean(100*(1-r[k]['cycles']/r[base]['cycles']) for r in prog.values())
    print(k,*[round(x,4) for x in [statistics.mean(dx),statistics.median(dx),100*(v['cycles']/agg['broadcast']['cycles']-1),gain,*[1000*v[j]/v['roi'] for j in ('deferred','delays','headlate','addr_late','branch_late')]]])
 if detail and 'bage' in agg:
    print('program case_cost_pct',*('join1 age1 users1 future1 age2 age3 bjoin bage busers bfuture'.split()))
    for pr,r in prog.items():
        print(pr,*[round(100*(r[k]['cycles']/r['broadcast']['cycles']-1),3) for k in 'join1 age1 users1 future1 age2 age3 bjoin bage busers bfuture'.split()])
if __name__=='__main__':
 for p in sys.argv[1:]:report(p)
