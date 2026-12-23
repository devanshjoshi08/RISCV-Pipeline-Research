"""Post-hoc rank diagnostics. This script uses retired oracle labels to
describe templates. No output from this module feeds the replay predictor.
"""
import csv
from collections import Counter,defaultdict
from pathlib import Path
prefix=0xfffff0d80000
def records():
 ng='temp/ng_site/int_1_0.lag64.csv'
 hints=iter([(int(r['n']),int(r['value']))for r in csv.DictReader(open('../memory/.build/carry.csv'))if r['pc']=='f48c'])
 q=next(hints,None)
 heap={int(r['n']):int(r['rank'])for r in csv.DictReader(open('../memory/.build/heap.csv'))}
 roots=[];scan=0;c=0;cuts=[];h=[];vis=[];calls=[];pending=0
 for r in csv.DictReader(open(ng)):
    pc=int(r['pc'],16)-prefix;n=int(r['macro']);y=int(r['taken'])
    if not 0<=pc<=0xffff:continue
    while q and q[0]<=n:h.append(q[1]);q=next(hints,None)
    if pc==0xf288:scan+=1
    if pc==0xf2cc:
       roots.insert(1,scan-1)
       if y:roots=roots[1:]+roots[:1]
    if pc==0xf458:pending=y
    if pc==0xf490:cuts.append(pending)
    if pc==0xf0a0 and not y:c+=1
    if pc==0xf184:vis.append((heap[n],y,int(r['prediction']),n))
    if pc==0xf240 and y:
       if vis and vis[0][3]>400000:yield roots,c,cuts,h,vis
       roots=[];scan=0;c=0;cuts=[];h=[];vis=[];pending=0
def describe():
 obs=defaultdict(Counter);stage=defaultdict(Counter);inserts=defaultdict(Counter)
 for roots,c,cuts,h,vis in records():
    k=len(cuts);d=roots[0]if roots else -1
    obs['root_minus_c'][d-c]+=1
    obs['len−forecast'][len(vis)-(c+k+len(roots))]+=1
    obs['cuts'][k]+=1
    if len(h)!=k:obs['h_cut_mismatch'][(len(h),k)]+=1
    if c<1:obs['c=0'][(d,k,len(vis)-len(roots))]+=1
    prefix=list(range(2,c+1))+([0]if c else [])
    for i,(y,b,p,n) in enumerate(vis):
       if i<c:
          guess=prefix[i];name='child'if i<c-1 else 'first'
       elif i<c+k:
          v=k-1-(i-c);name='cut'if v else 'origin'
          guess=h[v-1] if v else 0
          if v==0:inserts[('first',cuts[0])][y]+=1
          else:inserts[('rank',cuts[v])][y-guess]+=1
       elif i<c+k+len(roots)-1:
          guess=roots[1+i-c-k];name='root'
          if h and guess==h[-1]+1:inserts[('root',cuts[-1])][y-guess]+=1
       elif i==c+k+len(roots)-1:
          guess=1;name='tail';inserts[('tail',c>0)][y]+=1
       else:name='unmodeled';guess=-1
       row=stage[name]
       row['n']+=1;row['wrong']+=p!=b;row['nt']+=1-b;row['valid']+=guess==y
       row['valid_wrong']+=guess==y and p!=b
       if name in ('first','child','root'):inserts[(name,'all')][y-guess]+=1
 for name,v in obs.items():print(name,v.most_common(12))
 for name,v in stage.items():print(name,dict(v))
 for name,v in inserts.items():print(name,v.most_common(8))
if __name__=='__main__':describe()
