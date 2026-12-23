from collections import defaultdict,Counter
import csv
g=defaultdict(Counter)
pilot={(r['name'],r['bits']):int(r['rawWin']) for r in csv.DictReader(open('ambiguity.csv')) if r['role']=='6'}
for r in csv.DictReader(open('ambiguity_bounds.csv')):
 a=int(r['bits'])
 assert pilot[r['name'],r['bits']]==int(r['n'])
 g[a].update({k:int(v) for k,v in r.items() if k not in ('name','bits')})
 if a==12:
  print(r['name'],*[r[k] for k in 'n nRMW nUnknown nReady nEarly nShort orig dRaw dWin dNonRMW dEarly'.split()])
for k in g[0]:
 print(k,*[v[k] for v in g.values()])
