"""Paired cluster bootstrap by original lane. Conditional on one benchmark and sampler."""
import statistics as st
import csv,collections,random,sys
path=sys.argv[1] if len(sys.argv)>1 else 'results.csv'
rows=list(csv.DictReader(open(path)))
assert len(rows)%8==0 and len(rows)>0
rng=random.Random(311)
for d in rows:
 for k in d.keys()-{'method','source'}: d[k]=float(d[k])
 d['rate']=d['pass']/1024
print('Rejected:',len(rows)//8,'/',32*31,'lanes',len({r['lane'] for r in rows}))
print('method source  hamming  overlap  rate first  ind  bc')
for src in ['stale','staleQ','freshQ','same']:
 paired=collections.defaultdict(dict)
 for name in ['joint','prod']:
  data=[r for r in rows if r['method']==name and r['source']==src]
  print(name,src,*[round(st.mean(r[k] for r in data),5) for k in ['hamming','est','rate','first','ind','bc']])
  for r in data:paired[r['lane'],r['t']][name]=r['est']
 lanes=collections.defaultdict(list)
 for (lane,t),d in paired.items():lanes[lane].append(d['prod']-d['joint'])
 sums=[(sum(lanes[i]),len(lanes[i])) for i in range(32)]
 samples=[]
 for _ in range(4000):
  picked=rng.choices(sums,k=32)
  samples.append(sum(v for v,n in picked)/sum(n for v,n in picked))
 samples.sort()
 print('  gap',round(sum(v for v,n in sums)/len(paired),5),'95% cluster',round(samples[100],5),round(samples[3899],5),'positive',sum(v>0 for v,n in sums),'/',sum(n>0 for v,n in sums),'lanes')
print('Joint residual trials mean/max',st.mean(r['tries'] for r in rows),max(r['tries'] for r in rows))
print('hamming group  n  mean stale')
for h in range(1,9):
 a=[r['est'] for r in rows if r['method']=='prod' and r['source']=='stale' and int(r['hamming'])==h]
 if a: print(h,len(a),round(st.mean(a),4))
