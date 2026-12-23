from hidden_summary import *
def routes(label):
 r={}
 for f in pathlib.Path('.').glob(f'route-{label}-*.csv'):
    ds=f.stem.split('-',2)[-1]
    for z in csv.DictReader(open(f)):
       key=ds,z.pop('case'),int(z.pop('packed'));m=modes[int(z.pop('mode'))]
       r.setdefault(key,{})[m]={k:int(v) for k,v in z.items()}
 return r
def totals(label,base='nr_skip',baseline='X'):
 v=get(label);z=margin(label);r=routes(label);prev=get(baseline)
 for k,w in v.items():
    assert k in z and k in r
    for m,p in w.items():
       assert z[k][m]['miss']==p['miss']
       if m in prev.get(k,{}) and label=='A':assert prev[k][m]==p
 print(label,len(v))
 for ds in ['all','code','other']:
   q=[k for k in v if ds=='all' or (k[0] in ('server','gtrace_v2'))==(ds=='code')]
   if not q:continue
   print(ds,len(q),'errors gain errsT errsNT TAGE gain_rawTAGE p,n hittries hitwrites misswrong elig tries misswrites')
   for m in v[q[0]]:
     if not all(m in v[k] for k in q):continue
     def val(d,m,f):return sum(d[k][m][f] for k in q)
     print(m,val(v,m,'miss'),val(v,base,'miss')-val(v,m,'miss'),val(v,m,'ntmiss'),val(v,m,'tkmiss'),val(z,m,'tage'),val(z,base,'tage')-val(z,m,'tage'),sum(v[k][m]['miss']<v[k][base]['miss'] for k in q),sum(v[k][m]['miss']>v[k][base]['miss'] for k in q),*[val(r,m,f) for f in 'hit_accepted hit_writes target_wrong_longest target_wrong_tsc target_accepted target_writes'.split()])
if __name__=='__main__':totals(*sys.argv[1:])
