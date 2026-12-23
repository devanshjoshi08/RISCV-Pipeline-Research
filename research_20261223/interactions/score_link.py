import collections,csv,sys,statistics
for path in sys.argv[1:]:
    agg=collections.defaultdict(collections.Counter)
    by=collections.defaultdict(dict)
    for r in csv.DictReader(open(path)):
        g=(int(r['cut']),r['mode'])
        s=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
        agg[g].update(s)
        by[g][r['program']]=s
    keys='hit err extra ebad same equal distinct nonzero store cold novel novelbad novelx noveld novelmiss unrar unrarbad nopos noposbad'.split()
    print(path,' '.join(keys))
    for g in sorted(agg):
        s=agg[g]
        if g[0]!=32 and g[1] not in ('delta','eq'):continue
        print(*g,*[round(1000*s[k]/s['roi'],4) for k in keys])
    print('delta 32',' '.join('extra ebad novel novelbad'.split()))
    for pr,r in by[32,'delta'].items():
        print(pr,*[round(1000*r[k]/r['roi'],4) for k in ['extra','ebad','novel','novelbad']])
