from pathlib import Path
import csv,math,statistics as s
from collections import defaultdict
def compare(file):
    groups=defaultdict(lambda:defaultdict(dict))
    for z in csv.DictReader(open(Path(__file__).with_name(file))):
        if z['lane']=='11':continue
        groups[int(z['top']),int(z['history'])][int(z['lane'])][z['method']]=(float(z['ms']),int(z['calls']))
    for g,v in groups.items():
        print(file,*g,len(v),'joint calls',s.mean(r['joint'][1]for r in v.values()))
        for k in ['ARu4','independent','fresh']:
            dif=[r[k][1]-r['joint'][1]for r in v.values()]
            x=[math.log(r[k][0]/r['joint'][0])for r in v.values()]
            m=s.mean(x);half=2.201*s.stdev(x)/math.sqrt(len(x))if len(x)==12 else 0
            print(k,'wins',sum(p>0 for p in x),'delta waves',round(s.mean(dif),3),'ratio',round(math.exp(m),4),[round(math.exp(m+i*half),4)for i in [-1,1]] if half else '')
compare('trial.csv');compare('confirm.csv')
