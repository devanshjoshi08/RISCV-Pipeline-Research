from collections import Counter
import csv
rows=[{k:int(v) for k,v in r.items() if k!='case'}for r in csv.DictReader(open('bound.csv'))]
print('packed K cap delay phase Qsize peakU evict64 evict128 evict256 evict128miss read% misswait miss−2 ref_wait inc_wait missed_inc')
for pack in [0,1]:
 for K in [1,8,16]:
  for phase in [-1,0]:
   for cap in [0,2,4]:
     for d in [2,4]:
       b=[r for r in rows if (r['packed'],r['K'],r['phase'],r['cap'],r['delay'])==(pack,K,phase,cap,d)]
       if not b:continue
       z=sum(map(Counter,b),Counter());n=z['all_n'];m=z['bad_n']
       print(pack,K,cap,d,phase,max(r['queue'] for r in b),max(r['outstanding'] for r in b),*[round(100*z['all_'+x]/n,2)for x in ('r64','r128','r256')],round(100*z['bad_r128']/m,3),round(100*z['all_read']/n,2),*[round(z['bad_'+x]/m,3) for x in ('wait','wait2')],*[round(z['all_'+x]/n,3) for x in ('ref','extra')],round(z['bad_extra']/m,3))
