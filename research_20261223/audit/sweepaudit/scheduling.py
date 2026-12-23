"""Match unmodified per-lane counts to measured target shape costs. No measured E2E claims."""
import csv,sys,collections,statistics,math
from pathlib import Path
sources=[Path(f) for f in sys.argv[1:]]
if not sources:sources=[Path("cost.csv"),Path("transposed.csv")]
mean=statistics.mean;median=statistics.median
out=csv.writer(sys.stdout)
out.writerow("layout batch width top phase_samples seq_us width_us unequal maxabs ratio_Md ratio_L ratio_H block_calls tree_best tree_calls block_speed tree_speed lockstep_block lockstep_tree ratio_vs_strong".split())
for layout in sources:
 raw=list(csv.DictReader(layout.open())); assert raw
 for b in sorted({int(d['batch']) for d in raw}):
  panel=[d for d in raw if int(d['batch'])==b]
  widthset=sorted({int(d['width']) for d in panel})
  stamp=collections.defaultdict(dict)
  for d in panel:stamp[d['seed'],d['base'],d['rep']][int(d['width'])]=int(d['ns'])*1e-3
  assert all(sorted(t)==widthset for t in stamp.values())
  seq=median(r[1] for r in stamp.values())
  for w in widthset[1:]:
   ratio=[r[1]/r[w] for r in stamp.values()]
   rel=median(ratio);elapsed=median(r[w] for r in stamp.values())
   comp=[d for d in panel if int(d["width"]) in [1,w]]
   for top in [0,50]:
    path=Path(f"../../sweeps/w{w}k{top}.a.csv")
    if not path.exists():continue
    groups=collections.defaultdict(dict)
    for row in csv.DictReader(path.open()):
     groups[row['policy']][int(row['lane'])]=int(row['passes'])
    if len(groups)!=8 or any(sorted(r)!=list(range(8,20))for r in groups.values()):continue
    def counts(lock):
     return {name:mean(max(v[x] for x in range(lo,lo+lock)) for lo in range(8,20,lock)) for name,v in groups.items()}
    block='block-keep';co=counts(1);lock=counts(b)
    ref=min((k for k in co if k!=block),key=co.get)
    outr=[layout.stem,b,w,top,len(ratio),seq,elapsed,sum(int(d['changed']) for d in comp),max(float(d['max_abs']) for d in comp),rel,min(ratio),max(ratio),co[block],ref,co[ref],32*rel/co[block],32*rel/co[ref],32*rel/lock[block],32*rel/min(v for k,v in lock.items() if k!=block),co[ref]/co[block]]
    out.writerow([f'{z:.7g}' if isinstance(z,float) else z for z in outr])
