import csv,sys,collections,statistics
for path in sys.argv[1:]:
 rows=list(csv.DictReader(open(path))); cases=collections.defaultdict(list)
 for r in rows:cases[tuple(int(r[k]) for k in ('policy','banks','priority','cap','live'))].append(r)
 def metrics(r):
    x=lambda k:int(r[k]); avg=lambda k:x(k)/x('loads')
    return (100*avg('slow'),avg('probe_rows'),avg('scan_rows'),avg('direct_cells')+avg('slow_cells'),avg('excess_latency'),100*avg('late8'),100*avg('late32'),100*avg('released_winner'),100*x('stalls')/max(1,x('last')-x('first')),x('peak'),x('max_fast'),x('max_slow'))
 print(path,'slow%, pointers/ld, groups/ld, phys reads/ld, excess delay/ld, >8%, >32%, stale proxy%, pressure stall%, peak jobs, max fast, max slow')
 for k,rr in cases.items():
    values=[metrics(r) for r in rr];x=[statistics.mean(v) for v in zip(*values)]
    x[-3:]=[max(v) for v in list(zip(*values))[-3:]]
    print(str(k).ljust(22),*(f'{v:6.3f}' for v in x))
    if k==(10,8,2,32,1):
       for r,v in zip(rr,values):
          if v[4]>.12 or v[8]>.01 or v[-1]>100: print('  '+r['trace'].ljust(20),*(f'{a:6.3f}' for a in v))
