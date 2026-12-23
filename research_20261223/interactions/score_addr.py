import csv,sys,collections,statistics
def summary(path):
    a=collections.defaultdict(collections.Counter)
    prog=collections.defaultdict(dict)
    for r in csv.DictReader(open(path)):
        v=collections.Counter({k:int(m) for k,m in r.items() if m.isdecimal()})
        a[r['policy']].update(v);prog[r['program']][r['policy']]=v
    keys='good bad earlier earlier_hit earlier_miss anc other store dyn stack distinct'.split()
    print(path,len(prog),'mean% median% all%',*keys)
    for k,s in a.items():
        dx=[100*(1-c[k]['cycles']/c[k]['refcycles']) for c in prog.values()]
        print(k,round(statistics.mean(dx),4),round(statistics.median(dx),4),round(100*(1-s['cycles']/s['refcycles']),4),*[round(1000*s[x]/s['roi'],4) for x in keys])
    print('program','local','basis','all','all_anc','all_other_v','all_near','ideal')
    for name,p in prog.items():
        print(name,*[round(100*(1-p[k]['cycles']/p[k]['refcycles']),3) for k in ('local','basis','all','all_anc','all_other_v','all_near','ideal')])
if __name__=='__main__':
    for p in sys.argv[1:]:summary(p)
