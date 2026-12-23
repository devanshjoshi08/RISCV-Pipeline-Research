import csv,sys,collections,statistics
def score(path,detail):
    agg=collections.defaultdict(collections.Counter)
    cases=collections.defaultdict(dict)
    for r in csv.DictReader(open(path)):
        g=r['policy']
        a=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
        agg[g].update(a);cases[r['program']][g]=a
    keys='good wrong timely hit used chain chainhit chain2 crit crit_hit crit_chainhit crit_chain2 crit_xd'.split()
    print(path,'mean% all% w10% w25%',*keys)
    for p,s in agg.items():
        ref='none' if p in ('base','ideal','none') else 'union' if p=='plus' else 'base'
        mean=statistics.mean(100*(1-v[p]['cycles']/v[ref]['cycles']) for v in cases.values())
        print(p,round(mean,4),*[round(100*(1-(s['cycles']+s['wrong']*e)/agg[ref]['cycles']),4) for e in (0,10,25)],*[round(1000*s[k]/s['roi'],4) for k in keys])
    if detail:
        print('program union→plus% extra_correct extra_wrong crit crit_chainhit')
        for pr,v in cases.items():
            s=v['plus'];ref=v['union']
            print(pr,round(100*(1-s['cycles']/ref['cycles']),4),*[s[k] for k in ['good','wrong','crit','crit_chainhit']])
if __name__=='__main__':
    for path in sys.argv[1:]:score(path,False)
