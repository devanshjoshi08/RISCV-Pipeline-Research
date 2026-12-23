import csv,sys,collections,statistics
for path in sys.argv[1:]:
 rows=list(csv.DictReader(open(path))); groups=collections.defaultdict(list)
 print(path,'conflicts per 1k loads, accuracy% absolute, VP label, selective TP/FP per 1k victim, absolute high, pair, hybrid, unique, hard, recovered')
 def val(r):
    x=lambda k:int(r[k]);n=lambda k:1000*x(k)/x('loads')
    return [n('lost'),100*x('absolute')/x('eligible'),*(n(k+'_'+suffix) for k in ['victim','conf','pair','hyb','pair_unique'] for suffix in ['tp','fp']),n('hard'),n('pair_hard')]
 def show(k,v):print(str(k).ljust(21),*(f'{x:5.1f}' for x in v))
 for r in rows:
    k=tuple(int(r[x])for x in ('bytes','xor','share'));groups[k].append(r)
    if k==(8,0,1):show(r['trace'],val(r))
 for k,x in groups.items():show(k,map(statistics.mean,zip(*map(val,x))))
