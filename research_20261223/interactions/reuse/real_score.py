from collections import defaultdict
import sys, csv, random
def summarize(path):
    by=defaultdict(list)
    for r in csv.DictReader(open(path)):by[int(r['policy']),int(r['m'])].append({k:float(v) for k,v in r.items()})
    print(path)
    for (pol,m),rows in sorted(by.items()):
        n=sum(r['weight'] for r in rows)
        def avg(field):return sum(r['weight']*r[field] for r in rows)/n
        grouped=[]
        for lane in range(32):
            rl=[r for r in rows if r['lane']==lane]
            grouped.append((sum(r['weight']*(r['mixture']-r['single']) for r in rl),sum(r['weight'] for r in rl)))
        rr=random.Random(28550612)
        dist=[]
        for i in range(3000):
            g=rr.choices(grouped,k=32)
            dist.append(sum(x for x,y in g)/sum(y for x,y in g))
        dist.sort()
        if m==1:print('policy',pol,'positive',len(rows),'weight',round(n/(32*7),5),'samples | single mixture avghead nearest8 fresh | delta 95lo 95hi')
        print(m, *['%.5f'%avg(k) for k in ['single','mixture','avghead','nearest8','fresh']], '|', *['%.5f'%v for v in (avg('mixture')-avg('single'),dist[74],dist[2924])])
if __name__=='__main__':
    for p in sys.argv[1:]:summarize(p)
