import csv,sys,itertools
from statistics import median
from collections import Counter
def show(path):
 data={};times=set();groups=Counter()
 for row in csv.DictReader(open(path)):
    g,e,m,c,l,t=[int(row[v])for v in 'group engine mode cut layout trial'.split()]
    data[g,e,m,c,l,t]=float(row['ns']);times.add(t)
    groups[tuple(int(row[v])>>12 for v in 'tx0 tx1 rx0 rx1'.split())]+=1
 print(path,len(data),groups.most_common(3))
 with open(path.removesuffix('.csv')+'_summary.csv','w')as out:
    w=csv.writer(out);w.writerow('group engine layout cut baseline cut_only sham data save_vs_base save_vs_cut save_vs_sham wins_base wins_cut wins_sham'.split())
    for g,e,l in itertools.product(range(4),range(2),(1,8,256)):
       printrow=[]
       for c in (16,17,18,19):
         v=[[data[g,e,m,c if m else 0,l,t]for t in sorted(times)]for m in range(4)]
         z=[round(median(q),3)for q in v]
         deltas=[[x-y for x,y in zip(q,v[3])]for q in v[:3]]
         a=[round(median(q),3)for q in deltas]
         wins=[sum(y>0 for y in q)for q in deltas]
         w.writerow([g,e,l,c,*z,*a,*wins])
         if c==16:printrow=[g,e,l,*map(round,z),'|',*map(round,a),'|',*wins]
       print(*printrow,'cuts16/17/18/19',*[round(median(data[g,e,3,c,l,t]for t in times))for c in (16,17,18,19)])
for f in sys.argv[1:]or ['m5response.csv']:show(f)

