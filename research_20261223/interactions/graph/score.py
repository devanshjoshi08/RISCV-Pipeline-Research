#!/usr/bin/env python3
import sys,statistics as s,csv,collections,pathlib
base=pathlib.Path(__file__).resolve().parent
for f in sys.argv[1:] or ['scaled.csv']:
    rows=collections.defaultdict(dict)
    for r in csv.DictReader(open(base/f)):
        name=r.pop('name');lev=int(r.pop('level'));rows[name][lev]={k:int(v) for k,v in r.items()}
    print(f,len(rows))
    print('program                 loads    brerr    L1mpki   simple   offset   scaled   extra   timely12  fresh  indep   gross%')
    for k,q in rows.items():
        a=q[0]
        def rate(c,lev=1):return sum(q[j][c] for j in range(lev,4))*1000/a['roi']
        vals=[rate('total',0),a['errors']*1000/a['roi']]+[rate(c) for c in ['total','simple','base','scaled','extra','lead12','fresh','independent']]+[rate('gross')*.1*a['roi']/a['cycles']]
        print(f'{k[:24]:24s}',*[f'{v:7.3f}' for v in vals])
    for depth in range(4):
        def rate(c):return s.mean(sum(q[j][c] for j in range(depth,4))*1000/q[0]['roi'] for q in rows.values())
        print(depth,dict((k,round(rate(k),4)) for k in list(next(iter(rows.values()))[0].keys())[6:]))
