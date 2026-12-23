#!/usr/bin/env python3
import csv,collections,sys,statistics as s
from score_sector import read,speed
refs=read('hints26_long.csv')
for f in sys.argv[1:] or ['distance26.csv']:
    rows=collections.defaultdict(list)
    for a in csv.DictReader(open(f)):
        k=a.pop('name');x={key:int(v) for key,v in a.items()}
        if x['roi']==refs[k]['base']['roi']:assert x['elapsed']==refs[k]['base']['cycles']
        if x['branch'] and not x['abc']:rows[k].append(x)
    for k,q in rows.items():
        print(k,len(q),'median', {a:s.median(y[a] for y in q) for a in ['source_count','age','line','word','filtered','local','left']})
        print(' coverage',[[a]+[sum(y[a]<=z for y in q) for z in [512,2048,8192,32768]] for a in ['word','filtered','line']])
        print(' (branch,load,source,isstore,count)',[(tuple(hex(z) for z in a),n) for a,n in collections.Counter((y['branch'],y['reader'],y['source'],y['write']) for y in q).most_common(3)])
rows=read('distance_gate.csv')
for k,x in rows.items():
    assert x['base']['cycles']==refs[k]['base']['cycles']
    assert x['all2048_4']['cycles']==refs[k]['extra']['cycles']
print('mode,mean%,median%,max%,GCC%,LLVM%,gem5%')
for mode in next(iter(rows.values())):
    scores={k:speed(x,'base',mode) for k,x in rows.items()}
    print(mode,*[round(y,4) for y in [s.mean(scores.values()),s.median(scores.values()),max(scores.values())]+[v for k,v in scores.items() if k[:3] in ['721','723','735']]])
