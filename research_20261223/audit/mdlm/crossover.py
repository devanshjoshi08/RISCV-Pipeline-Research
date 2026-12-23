import csv,statistics as s
from pathlib import Path
from collections import defaultdict
data=defaultdict(dict);passes=defaultdict(list)
for z in csv.DictReader(open(Path(__file__).with_name('through.csv'))):
    if int(z['r'])<0:continue
    n,p,r=map(int,(z['n'],z['pair'],z['r']))
    data[n,p,r][z['method']]=float(z['ms'])
    passes[n,z['method']].append(int(z['calls']))
for n in (64,128):
    print('n',n)
    for key in ('soloAR','soloJoined','pairAR','pairJoined'):
        vals=[z[key] for k,z in data.items() if k[0]==n]
        print(key,'mean ms',round(s.mean(vals),3),'mean calls',s.mean(passes[n,key]))
    for a,b in [('soloAR','soloJoined'),('soloJoined','pairAR'),('soloAR','pairAR'),('pairAR','pairJoined'),('soloJoined','pairJoined')]:
        rates=[z[a]/z[b]for k,z in data.items()if k[0]==n]
        print(a,'/',b,round(s.geometric_mean(rates),4),[round(i,3) for i in rates])
