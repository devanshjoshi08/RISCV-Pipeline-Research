from reset import *
def check(qfun,pfun,n,T):
 groups=collections.defaultdict(Counter)
 for deck in product(range(T),repeat=n):
  old=();rows=[];p=[]
  for u in deck:
   p.append(pfun(old))
   row=sample(qfun(old),u)
   rows.append(row);old+=(row[1],)
  emit,left,_=step(rows,p)
  if not left:continue
  M=N=1;amb=[];up=[]
  for j,((q,x,u),P) in enumerate(zip(rows,p)):
   if j>=len(emit):
    _,y,_=left[j-len(emit)]
    orig={mapping(P,q).get((y,v),(y,v))[0] for v in range(N*P[y]//M,P[y])}
    if j+1<n and len(orig)>1:amb.append(j)
    if j+1<n and q[y]<P[y]:up.append(j)
   M*=q[x];N=min(M,N*P[x])
  for lab,reset in [('full',list(range(n-1))),('up',up),('amb',amb),('prefix',list(range(max(amb,default=-1)+1)))]:
   keep=tuple((u,P[y]) for j,(P,y,u) in enumerate(left,len(emit)) if j not in reset)
   key=lab,old[:-1],emit,tuple(y for _,y,u in left),tuple(v for _,v in keep)
   groups[key][tuple(u for u,_ in keep)]+=1
 failed={}
 for key,bag in groups.items():
  if len(bag)!=math.prod(key[-1]) or len(set(bag.values()))!=1:
   failed[key[0]]=key,bag
 return failed
if __name__=='__main__':
 from stress import randomlaws
 for T,n,a in [(2,4,2),(3,4,2),(4,4,2),(3,5,2),(3,5,3)]:
  for j in range(200):
   q=randomlaws(T,a,n);p=randomlaws(T,a,n)
   bad=check(q.__getitem__,p.__getitem__,n,T)
   if bad:
    print(T,n,a,j,'fails',bad,flush=True)
    with open(f'latent_{T}_{n}_{a}.json','w')as f:json.dump([(x,q[x],p[x])for x in q],f)
    for policy in ['amb-last','up-last','all-last']:
     print(' ',policy,result(q.__getitem__,p.__getitem__,n,n,policy)[:3])
    break
  else:print('clean',T,n,a,flush=True)
