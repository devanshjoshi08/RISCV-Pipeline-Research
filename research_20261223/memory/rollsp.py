import csv,sys,statistics,collections
P='data/'
def read(kind,suffix):
 ans=collections.defaultdict(dict)
 for r in csv.DictReader(open(P+kind+suffix+'.csv')):
    k=r['trace']
    if kind=='cohort.bound':id=r['policy']
    elif kind=='lead':id=(int(r['distance']),int(r['barrier']))
    else:id=(int(r['distance']),int(r['crossings']),int(r['model']),int(r['delayed']))
    ans[k][id]=r
 return ans
def metric(r,h,m):return 100*int(r[h])/max(1,int(r[m]))
for mode in sys.argv[1:]:
 print('SP_ENGINE',mode,'cyclesΔ; necessary%, upper%, all4gain%, 384 cover%, 1024 gated cover%, 1024 gap pp; residual after oracle union. Before and after pairs')
 def data(s):
    b,l,g=read('cohort.bound',s if s else '0'),read('lead',s if s else '.0'),read('gate',s if s else '.0')
    for t,group in g.items():
      if len(group)!=30:continue
      for d in [384,1024]:
        for k in [-1,0]:
          for col in ['cycles','gain','misses','saved']:assert l[t][d,k+1][col]==group[d,k,0,0][col]
      x=l[t][1024,1]
      yield t,[int(x['cycles']),*(metric(b[t][k],'selected','misses') for k in ['lower','upper']),metric(x,'gain','cycles'),metric(l[t][384,0],'saved','gain'),metric(x,'saved','gain'),metric(x,'gain','cycles')-metric(x,'saved','cycles'),metric(x,'gain','cycles')-metric(group[1024,0,5,0],'saved','cycles')]
 old=dict(data(''));new=dict(data('.sp'+mode))
 out=[]
 for t,v in new.items():
    z=old[t]
    r=[100*(v[0]/z[0]-1),*(j for a in zip(z[1:],v[1:]) for j in a)]
    print(f'{t:24}',*(f'{x:5.1f}' for x in r));out.append(r)
 if out:print(f'{"mean":24}',*(f'{statistics.mean(x):5.1f}' for x in zip(*out)))
