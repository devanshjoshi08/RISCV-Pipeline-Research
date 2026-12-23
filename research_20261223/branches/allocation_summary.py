"""Sum over cases separately for each common seed and measure dispersion."""
from contrast_report import *
def report(paths):
 by=defaultdict(Counter);per=defaultdict(Counter)
 for p in paths:
  x=read(p)
  for (n,g,s,m),r in x.items():
    by[g,s,m].update(r)
    per[g,m][p+'/'+n]+=r['net']
 for g in sorted({k[0] for k in by}):
  print(g)
  for m in sorted({k[2] for k in by if k[0]==g}):
    items=[z for (gen,s,t),z in by.items() if m==t and g==gen]
    mean=lambda key:st.mean(z[key] for z in items)
    cases=per[g,m]
    print('%12s %7d of %.1f, +%d -%d, extremes %s'%(m,mean('net'),mean('prior'),sum(x>0 for x in cases.values()),sum(x<0 for x in cases.values()),[(n.split('/')[-1],round(x/len(items)))for n,x in cases.most_common(2)+cases.most_common()[-2:]]))
if __name__=='__main__':report(sys.argv[1:])
