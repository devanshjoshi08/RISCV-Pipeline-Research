import csv,sys
from statistics import median
from collections import defaultdict,Counter
def report(path):
 obs={};A=set();B=set();T=set();groups=Counter()
 for r in csv.DictReader(open(path)):
    a,b,t,d=[int(r[z])for z in ('A','B','trial','rev')]
    tx,u,rx,v=[int(r[z])for z in ('tx0','tx1','rx0','rx1')]
    groups[tx>>12,u>>12,rx>>12,v>>12]+=1
    assert (d,a,b,t)not in obs
    obs[d,a,b,t]=float(r['ns']);A.add(a);B.add(b);T.add(t)
 A=sorted(A);B=sorted(B)
 print(path,groups.most_common(2))
 with open(path.removesuffix('.csv')+'_summary.csv','w')as out:
    w=csv.writer(out);w.writerow(['late','A','onset20','median72minus48','count_jumps20',*[f'B{b}'for b in B]])
    print('B',*B)
    for d in (0,1):
       rises=[]
       for a in A:
          v={b:median(obs[d,a,b,t]for t in T)for b in B}
          start=median(v[b]for b in (0,16,32))
          onset=next((b for b in B if v[b]-start>20),None)
          edge=max(((v[b]-v[l],b)for l,b in zip(B,B[1:])))
          n=sum(v[b]-v[l]>20 for l,b in zip(B,B[1:]))
          rises.append((a,round(edge[0]),edge[1]))
          w.writerow(['address'if d else 'data',a,onset,round(v[72]-v[48],3),n,*[round(v[b],3)for b in B]])
          if a%64==0:print(d,a,*[round(v[b])for b in B])
       print('peak transition (A,ns,B)',rises)
 with open(path.removesuffix('.csv')+'_fixed.csv','w')as out:
    w=csv.writer(out);w.writerow(['late','sum','A','B','ref_ns','alt_ns','saved_ns','wins20'])
    for d in (0,1):
       for s in A:
         if s not in B:continue
         base=median(obs[d,0,s,t]for t in T)
         for a in A:
            b=s-a
            if b not in B:continue
            alt=median(obs[d,a,b,t]for t in T)
            z=[obs[d,0,s,t]-obs[d,a,b,t]for t in T]
            w.writerow(['address'if d else 'data',s,a,b,round(base,3),round(alt,3),round(median(z),3),sum(q>20 for q in z)])
            if s==224 and a in (48,96,160,224):print('fixed224',d,a,round(base),round(alt),round(median(z)),sum(q>20 for q in z))
for path in sys.argv[1:]or ['m5gap.csv']:report(path)

