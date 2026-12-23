import csv,sys
from collections import Counter
from statistics import median
def analysis(path):
 data={};groups=Counter();ds=set();ws=set();ts=set()
 for r in csv.DictReader(open(path)):
    t,g,b,d,w,k=[int(r[u])for u in 'trial chain Bpos D W arm'.split()]
    groups[tuple(int(r[u])>>12 for u in 'tx0 tx1 rx0 rx1'.split())]+=1
    data[t,g,b,d,w,k]=(float(r['ns']),int(r['hit'])/int(r['n']))
    ts.add(t);ds.add(d);ws.add(w)
 ts=sorted(ts);ds=sorted(ds);ws=sorted(ws)
 print(path,len(data),groups.most_common(3))
 assert len(data)==len(ts)*2*3*7*len(ds)*len(ws)
 train=ts[:len(ts)//2];test=ts[len(ts)//2:]
 with open(path.removesuffix('.csv')+'_summary.csv','w')as f,open(path.removesuffix('.csv')+'_panel.csv','w')as u:
    out=csv.writer(f);out.writerow('chain Bpos D W k time hit ns_vs64 ns_vsNop hit_vs64'.split())
    p=csv.writer(u);p.writerow('chain Bpos D arm_first arm_last selection ns_near64 ns_far64 ns_nearFar sign_wins hit_nearFar exact64 prfm64 hit_near hit_far'.split())
    for g in [0,1]:
      for d in ds:
         def z(t,b,w,k):return data[t,g,b,d,w,k]
         def diff(t,b,w,k,control=4,m=0):return z(t,b,w,k)[m]-z(t,b,w,control)[m]
         slices=[ws[j:j+5]for j in range(len(ws)-4)]
         pred=lambda seq:median(sum(diff(t,0,w,2)for w in seq)/len(seq)for t in train)
         for b in [0,56,64]:
            near,far=(3,2)if b==56 else(2,3)
            for w in ws:
               for k in range(7):
                  v=[median(z(t,b,w,k)[q]for t in ts)for q in (0,1)]
                  v.extend(median(diff(t,b,w,k,r,q)for t in ts)for r,q in [(4,0),(0,0),(4,1)])
                  out.writerow([g,b,d,w,k,*[round(q,5)for q in v]])
            for side in [1,-1]:
               seq=max(slices,key=lambda seq:side*pred(seq))
               def score(k,c=4,q=0):
                  return [sum(diff(t,b,w,k,c,q)for w in seq)/len(seq)for t in test]
               def hit(k):
                  return median(sum(z(t,b,w,k)[1]for w in seq)/len(seq)for t in test)
               v=[median(score(near)),median(score(far)),median(score(near,far)),sum(side*q>0 for q in score(near,far)),median(score(near,far,1)),median(score(1)),median(score(6)),hit(near),hit(far)]
               p.writerow([g,b,d,seq[0],seq[-1],side,*[round(q,5)for q in v]])
               if b==0:print(g,d,('peak'if side>0 else 'low '),seq[0],seq[-1],'near/far',*[round(q,1)for q in v[:4]],'hit',round(100*v[4]),'ex/pref',*[round(q)for q in v[5:7]])
 for g in [0,1]:
    rows=list(csv.DictReader(open(path.removesuffix('.csv')+'_panel.csv')))
    for side in [1,-1]:
       a=[r for r in rows if int(r['chain'])==g and int(r['selection'])==side]
       print(g,side,'med across layouts+delays',*[round(median(float(r[q])for r in a),3)for q in 'ns_near64 ns_far64 ns_nearFar hit_nearFar exact64 prfm64'.split()],sum(int(r['sign_wins'])for r in a),'/',len(test)*len(a))
for p in sys.argv[1:] or ['m5line.csv']:analysis(p)

