from summary import group,rows
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'data'
keys='loads lmiss ljoin ljoinStore olderJoin lwalk lwalkQ residualQ priorLate late1 late16 late64 extra1 dataBlocked pwalks'.split()
print('alias',*keys)
for p in ('alias9','aliastest9'):
   a=list(rows(root/f'page.{p}.csv'))
   for w in (0,4,2):
      b=[x for x in a if x['walkSlots']==w]
      print(p,w,*(sum(int(r[k]) for r in b) for k in keys))
for p in ('shadow9','shadowtest9'):
   d=group(root/f'page.{p}.csv')
   print('sizes primary ptrHits same baseline deltaLoads splitDelta winners maxDelta maxTrace')
   for k,n in [(64,48),(128,80),(128,96),(128,112),(128,128),(256,208),(384,304)]:
      z=[];nms=[]
      for name,m in d.items():
         if (n,0) not in m:continue
         x=m[k,1]; y=m[n,0]
         assert x['hits']==x['loadHits']+x['storeHits']
         for (size,policy),r in m.items():
             if policy==0:assert r['primary']-r['hits']==r['unifiedMiss'],(name,r)
         c=(x['hits']-y['hits'])*7-(x['hits']-x['same'])
         z.append([x['primary'],x['hits'],x['same'],y['hits'],x['loadHits']-y['loadHits'],c])
         nms.append(name)
      if z:
         best=max(range(len(z)),key=lambda i:z[i][-1])
         print(p,k,n,*map(sum,zip(*z)),sum(r[-1]>0 for r in z),z[best][-1],nms[best])
