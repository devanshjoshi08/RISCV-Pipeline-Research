#!/usr/bin/env python3
import sys,statistics as s
from score_sector import read,speed
for f in sys.argv[1:] or ['cluster26.csv']:
    rows=read(f)
    ref=read('hints26_long.csv' if 'long' in f else 'hints26.csv')
    for k,x in rows.items():assert x['none16']['ref']==ref[k]['base']['cycles']
    print(f,len(rows))
    print('mode     errors/ki  second/ki  same/ki  addrs/ki   used/ki   waiting/ki   avg%   median%   max%')
    for m in next(iter(rows.values())):
        vals=[speed(x,'none16',m) for x in rows.values()]
        rate=lambda k:s.mean(x[m][k]*1000/x[m]['roi'] for x in rows.values())
        print(f'{m:12s}',*[f'{rate(k):.4f}' for k in ['errors','second','errors_same','errors_addr','used','used_wait']],*[f'{v:.4f}' for v in (s.mean(vals),s.median(vals),max(vals))])
    for k,x in rows.items():
        print(k,*[round(speed(x,'none16',m),3) for m in ['same16','same64','same128','address64','line64','perfect64']])
