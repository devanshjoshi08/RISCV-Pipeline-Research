#!/usr/bin/env python3
import sys,statistics as s
from score_sector import read,speed
for f in sys.argv[1:] or ['neighbor26.csv','neighbor26_long.csv']:
    rows=read(f)
    ref=read('hints26_long.csv' if 'long' in f else 'hints26.csv')
    first=read('cluster26.csv')
    for k,x in rows.items():
        assert x['base']['cycles']==ref[k]['base']['cycles']
        if x['base']['roi']==650000 and x['base']['span']==64:
            assert x['line']['cycles']==first[k]['line64']['cycles']
            assert x['shared']['cycles']==first[k]['same64']['cycles']
    print(f,len(rows))
    print('mode     used/ki   avg%   median%   max%')
    for m in next(iter(rows.values())):
        vals=[speed(x,'base',m) for x in rows.values()]
        rate=lambda k:s.mean(x[m][k]*1000/x[m]['roi'] for x in rows.values())
        print(f'{m:12s}',f'{rate("used"):.4f}',*[f'{v:.4f}' for v in (s.mean(vals),s.median(vals),max(vals))])
    print('program                line  version shared  disjoint clean   new   bit   noalias')
    for k,x in rows.items():
        print(k,*[round(speed(x,'base',m),3) for m in ['line','version','shared','disjoint','clean','new','bit','noalias']])
