"""Join nominal transfer and pilot once per suite/trace. Compare extra policies."""
import csv, pathlib as pl, statistics as st, collections as co
from ng_run import modes
def read(files,seed=-1):
 d=co.defaultdict(dict)
 for path in files:
  ds=path.stem.split('-',3)[-1]
  for r in csv.DictReader(path.open()):
   if int(r['seed'])!=seed:continue
   mode=modes[int(r.pop('mode'))]
   name=r.pop('trace')
   x=d[ds,name]
   if mode in x:assert x[mode]==r
   x[mode]=r
 return d
def main():
 cases=list(csv.DictReader(open('panel.csv')))
 files=sorted(pl.Path().glob('ng-[PKXL]-0-*.csv'))
 all=read(files)
 selected=['exact','deep','key3','pc3','key2','stream']
 cols='dataset case pilot ref total roi'.split()+selected
 out=[]
 for r in cases:
  x=all[r['dataset'],r['case']]
  if set(selected+['stock'])-x.keys():continue
  ref=int(x['stock']['ref']); n=int(x['stock']['total']);assert n==int(r['total'])
  net=[]
  for m in selected:
   assert int(x[m]['ref'])==ref
   net.append(ref-int(x[m]['miss']))
  out.append(dict(zip(cols,[r['dataset'],r['case'],int(r['pilot']),ref,n,int(r['roi']),*net],strict=True)))
 if len(out)==len(cases):
  with open('ng_summary.csv','w') as fp:
   w=csv.DictWriter(fp,cols);w.writeheader();w.writerows(out)
 sets=sorted(set(r['dataset'] for r in out))
 print('group    n    ref      roi  '+' '.join('%6s'%m for m in selected))
 for label in ['pilot','outside','both',*sets]:
  h=[r for r in out if label in ('both','pilot' if r['pilot'] else 'outside',r['dataset'])]
  if not h: continue
  sums=[sum(r[f] for r in h) for f in ['ref','roi',*selected]]
  print('%8s %2d %6d %8d '%(label,len(h),*sums[:2]),' '.join('%+6d'%v for v in sums[2:]))
 for m in selected:
  if not out:continue
  print(m,'wins',sum(r[m]>0 for r in out),'loss',sum(r[m]<0 for r in out),'median MPKI %+.5f'%st.median(r[m]*1e3/r['roi'] for r in out))
if __name__=='__main__':main()
