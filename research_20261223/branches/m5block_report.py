import csv,sys
from statistics import median
from collections import defaultdict,Counter
def report(path):
 d=defaultdict(dict);groups=Counter()
 for r in csv.DictReader(open(path)):
    g,e,b,m,l,t=[int(r[k])for k in 'group engine cut mode layout trial'.split()]
    assert g==0 and t not in d[e,b,m,l];d[e,b,m,l][t]=float(r['ns'])
    groups[tuple(int(r[v])>>12 for v in 'tx0 tx1 rx0 rx1'.split())]+=1
 assert len(d)==3*13*3 and all(len(v)==20 for v in d.values())
 print(path,groups.most_common(2))
 with open(path.removesuffix('.csv')+'_summary.csv','w')as f:
    w=csv.writer(f);w.writerow('layout engine block plain std reserved sham data global_med global_engine global_block global_mode save_plain save_std save_reserve save_sham save_global wins_global'.split())
    for l in [1,8,256]:
       ref=min((k for k in d if k[3]==l and k[2]<=2),key=lambda k:median(d[k].values()))
       print(l,'control',ref,round(median(d[ref].values())))
       for e in range(3):
          for b in [4,8,16]:
             cases=[(e,0,0,l)]+[(e,b,m,l)for m in range(1,5)]
             v=[median(d[k].values())for k in cases+[ref]]
             dif=[[d[k][t]-d[cases[4]][t]for t in range(20)]for k in cases[:4]+[ref]]
             sv=[median(z)for z in dif];wins=sum(z>0 for z in dif[-1])
             w.writerow([l,e,b,*[round(z,3)for z in v],*ref[:3],*[round(z,3)for z in sv],wins])
             if b==8:print('   ',e,*[round(z)for z in v[:5]],'|',*[round(z)for z in sv],wins)
for p in sys.argv[1:]or ['m5block.csv','m5block_test.csv']:report(p)

