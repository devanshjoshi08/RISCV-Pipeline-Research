#!/usr/bin/env python3
"""Per-window metrics. Geometric means are across windows in each input file."""
import csv,collections,sys,statistics
for filename in sys.argv[1:]:
    rows=collections.defaultdict(dict)
    with open(filename) as f:
        for r in csv.DictReader(f):
            name=r.pop('trace');mode=r.pop('mode');rows[name][mode]={k:int(v) for k,v in r.items()}
    if not rows:raise ValueError(filename)
    modes=list(next(iter(rows.values())))
    speeds={m:[] for m in modes}
    print(filename,'\nname  extra_reads  pressure>16%  peak  droppedRFO%  occupancy_ratio  '+' '.join(modes))
    for name,x in rows.items():
        b=x['fixed16'];unc=x['fixed48'];q=x['oct16']
        ratio=q['active_integral']/max(1,q['tag_integral'])
        for m in modes:speeds[m].append(b['cycles']/x[m]['cycles'])
        print(name,b['extra_reads'],round(unc['over16cycles']/unc['cycles']*100,1),unc['peak'],round(100*b['dropped_rfo']/max(1,b['dropped_rfo']+b['store_alloc']),1),round(ratio,2),*[round(100*(speeds[m][-1]-1),2) for m in modes])
    print('geomean %',*[round((statistics.geometric_mean(speeds[m])-1)*100,3) for m in modes])
