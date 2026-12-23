from reset import *
raw=json.load(open('target_5.json'))
def simplify(default_q,default_p):
 q={tuple(x):a[0]for x,a,b in raw};p={tuple(x):b[0]for x,a,b in raw}
 qfun=lambda x:(q[x],3-q[x]);pfun=lambda x:(p[x],3-p[x])
 bad=lambda:result(qfun,pfun,5,5,'up-last')[0] and result(qfun,pfun,5,5,'amb-last')[0]
 for d,default in [(q,default_q),(p,default_p)]:
  for k in reversed(d):
   if d[k]==default:continue
   old=d[k];d[k]=default
   if not bad():d[k]=old
 print('defaults',default_q,default_p,'changes',[(name,''.join(map(str,x)),v)for name,d,u in [('q',q,default_q),('p',p,default_p)]for x,v in d.items()if v!=u],flush=True)
 print('result',result(qfun,pfun,5,5,'up-last'),flush=True)
for a,b in [(1,0),(1,2),(1,1)]:simplify(a,b)
