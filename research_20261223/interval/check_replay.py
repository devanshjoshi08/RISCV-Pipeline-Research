from pathlib import Path
from collections import defaultdict
import csv,statistics
D=Path(__file__).resolve().parent
base={}
for a in ['cbp','v2','phase2']:
 for r in csv.DictReader((D.parent/'memory/data'/('tails.'+a+'.9.0.csv')).open()):
    t=r['trace']
    if t.startswith('first_'):t=t[6:]+'_0_0'
    elif t.startswith('fresh_'):t=t[6:]+'_1_0'
    elif '.'in t:t+='.0-16'
    base[t]=r
cases=defaultdict(list)
for r in csv.DictReader((D/'replay.csv').open()):
    key=tuple(int(r[k]) for k in ['bytes','entries','k','mix','combine'])
    cases[key].append(r)
cfg=(8,512,2,0,0)
checked=0
diff=[]
for r in cases[cfg]:
    t=r['trace']
    if t not in base:print('no reference',t);continue
    checked+=1
    for k,w in [('loads','ld'),('reads','frag'),('slow','slow'),('fix8_cycles','age8_svc'),('fix8_wait','age8_wait'),('fix8_peak','age8_max'),('fix16_peak','age16_max')]:
        if w not in base[t]:print('no',w);continue
        if r[k]!=base[t][w]:diff.append((t,k,r[k],base[t][w]))
print('cases',checked,'disagreements',len(diff),diff[:4])
print('geometry    read/L write/S tags/L slow%   svc wait peak static>retire peak+')
for k,v in cases.items():
    def s(f):return sum(int(r[f])for r in v)
    def mx(f):return max(int(r[f])for r in v)
    print('.'.join(map(str,k)),*[round(x,3)for x in [s('reads')/s('loads'),s('writes')/s('stores'),s('requests')/s('loads'),s('slow')*100/s('loads')]],s('fix8_cycles'),s('fix8_wait'),mx('fix8_peak'),s('reclaim8_cycles'),s('reclaim8_wait'),mx('reclaim8_peak'))
for r in cases[cfg]:
    if int(r['fix8_peak'])>=30:print(r['trace'],*[r[k]for k in ['fix8_peak','reclaim8_peak','fix16_peak','reclaim16_peak']])
