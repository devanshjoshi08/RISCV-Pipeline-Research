#!/usr/bin/env python3
import sys,statistics as s
from score_sector import read,speed
for path in sys.argv[1:] or ['hints26.csv']:
    rows=read(path);ref=read('early26.csv');qs=list(rows.values())
    for k,x in rows.items():
        wait=x['base']['wait']
        if x['base']['roi']==ref[k]['base']['roi']:
            for a,b in [('base','base'),('any','word'+str(wait)),('fresh','bit'+str(wait))]:
                if b in ref[k]:assert x[a]['cycles']==ref[k][b]['cycles']
    print(path,len(rows))
    print('program             any      known   cold    line    ABC    past   fresh   priorline   priornew')
    for k,x in rows.items():
        print(f'{k:20s}',*[round(speed(x,'base',m),3) for m in ('any','known','cold','line','abc','past','fresh','priorline','priornew') if m in x])
    def show(a,b):
        v=[speed(x,a,b) for x in qs]
        r=s.mean(x[b]['redirects']*1000/x[b]['roi'] for x in qs)
        print(f'{a+">"+b:20s} {r:9.5f} {s.mean(v):8.4f} {s.median(v):8.4f} {max(v):8.4f}')
    print('policy             redirects/k   avg%    median%    max%')
    for m in qs[0]:show('base',m)
    show('abc','union')
