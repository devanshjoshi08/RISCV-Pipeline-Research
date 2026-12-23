#!/usr/bin/env python3
import csv,sys,statistics as s
from score_sector import read,speed
for source in sys.argv[1:] or ['steer26.csv']:
    rows=read(source);qs=list(rows.values())
    controls=read('sector26.csv')
    for k,x in rows.items():
        for m in ['base','all']:
            assert x[m]['cycles']==controls[k][m]['cycles']
        for m in ['best_line','any_line']:
            assert x[m]['onlyset']<=x[m]['opportunity']-x[m]['good']
        for m in ['best_ea','any_ea']:
            assert x[m]['onlyline']<=x[m]['opportunity']-x[m]['good']
    print(source,len(qs),'rows')
    def show(a,b):
        t=[speed(x,a,b) for x in qs]
        def mk(n):return s.mean(x[b][n]*1000/x[b]['roi'] for x in qs)
        print(f'{a:13s} {b:13s} {mk("good"):7.2f} {mk("wrong"):7.2f} {mk("onlyset"):7.3f} {mk("onlyword"):7.3f} {s.mean(t):8.4f} {s.median(t):8.4f} {min(t):8.4f} {max(t):8.4f}')
    print('from          to             good/k  miss/k  onlyset onlyword  avg%   median%   min%   max%')
    for mode in ['pick_','best_','any_']:
        for a,b in [('','ea'),('ea','line'),('line','set'),('sector','word'),('ea','offset')]:
            show(mode+a if a else 'base',mode+b)
    print('program          pick line→set   best line→set   any line→set')
    for k,x in rows.items():print(k,*[round(speed(x,a+'line',a+'set'),4) for a in ['pick_','best_','any_']])
