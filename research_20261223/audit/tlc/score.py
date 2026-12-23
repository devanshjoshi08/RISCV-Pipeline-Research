import csv,statistics as s,sys
from collections import defaultdict
from pathlib import Path
z=defaultdict(lambda:defaultdict(dict))
for d in csv.DictReader(open(Path(__file__).with_name('paired.csv'))):
    z[int(d['T'])][int(d['lane'])][d['mode']]=d
for n,a in z.items():
    for lane,g in a.items():
        assert len(g)==4
        assert len({(d['tape'],d['final'])for d in g.values()})==1
    for m in ['fast','guard16','guard32']:
        ms=lambda r:float(r['ms'])
        ratio=[min(ms(g['fast']),ms(g['dense']))/ms(g[m])for g in a.values()]
        origin=[ms(g['dense'])/ms(g[m])for g in a.values()]
        print(n,len(a),m,'baseline',round(s.geometric_mean(origin),4),'min',round(s.geometric_mean(ratio),4),[round(i,3)for i in ratio])
