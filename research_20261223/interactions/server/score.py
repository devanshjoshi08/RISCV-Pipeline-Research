import csv,collections,sys
def score(p):
    meta=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
    detail=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
    for r in csv.DictReader(open(p+'.csv')):
        cfg,origin,name,mode,rtype=[r[k] for k in ('layout','origin','program','mode','type')]
        s=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
        meta[cfg,origin][mode,rtype].update(s)
        if cfg=='base':detail[name,origin][mode,rtype].update(s)
    def row(x):
        ref=x['itp','i']
        roi=ref['roi']/1000
        r1=x['strict','i'];r2=x['strict','d']
        return [ref['inst']/1000000,*[y/roi for y in [
            ref['l1'],x['lru','i']['repeat'],ref['walk'],ref['first'],ref['repeat'],ref['icold'],ref['jump'],ref['xmiss'],
            r1['warmfix']-r1['warmharm'],r2['warmharm']-r2['warmfix'],
            x['itp','d']['repeat']-x['lru','d']['repeat'],x['private','i']['repeat'],x['min_private','i']['repeat']
        ]]]
    print(p,'origin instM iTLB LruRepeat ItpWalk ItpFirst ItpRep IcacheMiss Jump PrivateHit StrictNet DataCost ItpDataVsLRU IonlyRep IoptRep')
    for (cfg,origin),x in meta.items():
        if not x['itp','i']['inst']:continue
        print(cfg,origin,*[round(r,4) for r in row(x)])
    for (n,o),x in detail.items():
        if o!='low':continue
        print(n,o,*[round(r,4) for r in row(x)])
    paths=list(csv.DictReader(open(p+'_paths.csv')))
    for terms in [('page_digest',),('page_digest','history_digest')]:
        seen=collections.defaultdict(set)
        for r in paths: seen[tuple(r[k] for k in terms)].add(r['program'])
        print(len(paths),'high events','distinct',terms,len(seen),'shared',sum(len(v)>1 for v in seen.values()),'shared events',sum(len(seen[tuple(r[k] for k in terms)])>1 for r in paths))
if __name__=='__main__':
 for p in sys.argv[1:]:score(p)
