import csv,sys,collections,statistics
for path in sys.argv[1:]:
 rows=list(csv.DictReader(open(path))); cases=collections.defaultdict(list)
 for r in rows:cases[tuple(int(r[k]) for k in ('policy','banks','live'))].append(r)
 def metrics(r):
    x=lambda k:int(r[k]); avg=lambda k:x(k)/x('loads')
    assert x('retry')==x('retry_ports')
    return (100*avg('retry'),100*avg('retry_direct'),100*avg('retry_slow'),100*avg('retry_actual'),avg('excess_latency'),100*avg('late8'),100*avg('late32'),100*x('stalls')/max(1,x('last')-x('first')),x('retry_max'),x('max_fast'),x('max_slow'))
 print(path,'retry%, fast/all%, slow/all%, drained%, excess cycles/load, >8%, >32%, pressure stall%, worst retry lag, peak fast, peak slow')
 for k,rr in cases.items():
    values=[metrics(r) for r in rr];x=[statistics.mean(v) for v in zip(*values)]
    x[-3:]=[max(v) for v in list(zip(*values))[-3:]]
    print(str(k).ljust(15),*(f'{v:6.3f}' for v in x))
    if k==(10,8,6):
       print('  worst stall',max((v[7],r['trace']) for v,r in zip(values,rr)), 'max retry%',max((v[0],r['trace']) for v,r in zip(values,rr)))
