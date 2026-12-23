import csv,sys
for path in ('sage','olmo'):
 d={}
 L,E=(40,256)if path=='sage'else(16,64)
 B=32
 idx=E//B
 for r in csv.DictReader(open('work/'+path+'.csv')):
  a=d.setdefault((r['mode'],int(r['fold'])),[[[0,0,0]for i in range(B+1)]for l in range(L)])
  z=a[int(r['layer'])][int(r['capacity'])//idx]
  z[0]+=int(r['layers'])
  z[1]+=int(r['layers'])-int(r['m0'])
  z[2]+=sum(i*int(r['m'+str(i)])for i in range(1,9))
 def solve(a,c):
  prev=[0]
  par=[]
  for l in range(L):
   n=min(len(prev)+B,L*16+1)
   cost=[0]*n;parent=[0]*n
   row=[x+c*h for s,h,x in a[l]]
   for i in range(n):
    v,k=min((v+prev[i-k],k)for k,v in enumerate(row)if 0<=i-k<len(prev))
    cost[i]=v;parent[i]=k
   par.append(parent)
   prev=cost
  def choice(w):
   x=[]
   for p in reversed(par):k=p[w]; x.append(k); w-=k
   assert w==0
   return list(reversed(x))
  return {b:choice(b*L)for b in (2,4,6,8,12,16)}
 with open(path+'.csv','w')as h:
  f=csv.writer(h);f.writerow('mode,split,capacity,setup,placement,rows,used,miss,allhit,cost,active,mincap,maxcap'.split(','))
  for (mode,fold),a in d.items():
   for c in [0,2,6,20]:
    opts={'fixed':{b:[b]*L for b in (2,4,6,8,12,16)}, 'fit':solve(d[(mode,1-fold)],c)}
    for form,bounds in opts.items():
     for b,x in bounds.items():
      n,g,m=map(sum,zip(*(a[i][k]for i,k in enumerate(x))))
      f.writerow((mode,fold,b*idx,c,form,n,g,m,1-g/n,(m+c*g)/n,sum(v>0 for v in x),min(x)*idx,max(x)*idx))
