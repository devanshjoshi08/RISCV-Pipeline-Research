"""Compare diagnostic control cases to existing trajectories, native vs mod32."""
from ng_summary import *
def main():
 nominal=read(sorted(pl.Path().glob('ng-[PKXL]-0-*.csv')))
 d=read(sorted(pl.Path().glob('ng-Gap-0-*.csv')))
 rows=[];equal=co.Counter()
 for pair,r in sorted(d.items()):
  assert pair in nominal
  baseline=nominal[pair]
  for mode in {'stock','exact','key3','key2'}:
    equal[mode]+=int(r[mode]==baseline[mode])
  z={m:int(r[m]['ref'])-int(r[m]['miss']) for m in r}
  rows.append(dict(suite=pair[0],name=pair[1],ref=int(r['stock']['ref']),**z))
 assert rows
 print('nominal matching digests & all fields',equal,'of',len(d))
 print('%3s %10s %6s %6s %6s %8s %7s %6s'%('n','mode','delta','wins','loss','vetoes','writes','depth'))
 for m in rows[0].keys():
  if m in ['suite','name','ref']:continue
  v=[r[m] for r in rows]
  sums=lambda code:sum(int(r[m][code]) for r in d.values())
  print('%3d %10s %+6d %6d %6d %8d %7d %6.2f'%(len(v),m,sum(v),sum(i>0 for i in v),sum(i<0 for i in v),sums('banned'),sums('writes'),sums('depthsum')/max(1,sums('writes'))))
 with open('ng_gap.csv','w') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
if __name__=='__main__':main()
