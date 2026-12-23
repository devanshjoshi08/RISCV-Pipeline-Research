from cold_report import *
def summary(label):
 r=load(Path('.').glob(f'cold-{label}-*.csv'))
 for s in sorted({k[0] for k in r}):
  for i in [0,1,2,9,10,11]:
   rows=[v for k,v in r.items() if k[0]==s and k[2]==i]
   if rows: print(label,s,i,len(rows),sum(v['nt']['miss'] for v in rows),*[sum(v['nt']['miss']-v[m]['miss'] for v in rows) for m in ['csc','csccold','basis','geom','len','lenonly','addr','all','allhot']])
if __name__=='__main__':
 print('label set group cases NT csc csccold basis geom len lenonly addr all allhot')
 for l in sys.argv[1:]:summary(l)
