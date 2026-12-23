#!/usr/bin/env python3
from score_sector import read
import sys,statistics as s
for path in sys.argv[1:] or ['join26.csv','join26_long.csv']:
    rows=read(path)
    ref=read('hints26_long.csv' if 'long' in path else 'hints26.csv')
    for k,x in rows.items():assert x['base']['cycles']==ref[k]['base']['cycles']
    print(path,len(rows))
    print('per_ki        waits  shared  timely earlier events events4 noStore priorBad  gross%   dates%')
    for mode in next(iter(rows.values())):
        y=[x[mode] for x in rows.values()];t=sum(z['roi'] for z in y)
        def ki(n):return sum(z[n] for z in y)*1000/t
        def nominal(n):return s.mean(z[n]*100/z['cycles'] for z in y)
        print(f'{mode:12s}',*[f'{ki(n):.5f}' for n in ['waits','shared','timely','earlier','events','events4','eventsfree','eventsarm']],*[f'{nominal(n):.5f}' for n in ['payback','room']])
    for name,x in rows.items():
        q=x['base']
        print(f'{name:21s}',*[q[key] for key in ['waits','shared','misses','free','events','events4','eventsarm','payback','room']])
