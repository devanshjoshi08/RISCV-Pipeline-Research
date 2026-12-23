import csv,sys,collections
for f in sys.argv[1:]:
    d=collections.defaultdict(dict)
    for r in csv.DictReader(open(f)):
        k=tuple(r[s] for s in ('T','lane','seed','path'))
        arm=(r['mode'],r['b']);assert arm not in d[k];d[k][arm]=r
    for k,v in d.items():
        base=v['dense','32']
        for a,r in v.items():
            assert (r['tape']==base['tape'])==all(int(r[c])==0 for c in ['wrong','pos_wrong','conf_wrong'])
            if not int(r['wrong']) and not int(r['pos_wrong']):assert r['out']==base['out']
    print(f,'cases',len(d),'matched tapes',sum(len({r['tape'] for r in v.values()})==1 for v in d.values()),'matched final outputs',sum(len({r['out'] for r in v.values()})==1 for v in d.values()))
