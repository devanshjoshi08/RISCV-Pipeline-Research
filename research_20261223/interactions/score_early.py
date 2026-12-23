#!/usr/bin/env python3
import sys,statistics as s
from score_sector import read,speed
for name in sys.argv[1:] or ['early26.csv']:
    rows=read(name);controls=read('sector26.csv');qs=list(rows.values())
    print(name,len(qs))
    for k,x in rows.items():
        if x['base']['roi']==controls[k]['base']['roi']:assert x['base']['cycles']==controls[k]['base']['cycles']
    print('program         MPKI   missKI   miss4  solo4   zero4    bit4   bit20')
    for k,x in rows.items():
        base=x['base']
        print(f'{k:21s}',*[round(base[key]*1000/base['roi'],3) for key in ('err','near')],*[round(speed(x,'base',m),3) for m in ('miss4','solo4','zero4','bit4','bit20')])
    print('policy             redirects/k   avg%    median%    max%')
    for m in qs[0]:
        v=[speed(x,'base',m) for x in qs]
        r=s.mean(x[m]['redirects']*1000/x[m]['roi'] for x in qs)
        print(f'{m:20s} {r:9.5f} {s.mean(v):8.4f} {s.median(v):8.4f} {max(v):8.4f}')
