from pathlib import Path
import csv,sys,statistics
def report(path):
 data=list(csv.DictReader(open(path)))
 assert data
 print(Path(path).name)
 for cfg in dict.fromkeys(r['config']for r in data):
  by={}
  for r in data:
   if r['config']==cfg:by.setdefault(r['name'],{})[int(r['mode'])]=r
  modes=sorted(set.intersection(*(set(v)for v in by.values())))
  print(cfg,len(by),' '.join(['%s=%d'%(k,sum(int(v[0][k])for v in by.values()))for k in ['loads','pairL','pairS','crossL','crossS','changedL','changedOther','later','earlier','positive','negative']]))
  for m in modes:
    if m==0:continue
    base=8 if m in (11,15) else 0
    field=lambda r,k:int(r[k])
    diff=lambda v,k:field(v[m],k)-field(v[base],k)
    rows=[(100*diff(v,'roi_cycles')/field(v[base],'roi_cycles'),diff(v,'misses'),k,diff(v,'roi_cycles')) for k,v in by.items()]
    if 'fixed' in str(path):assert all(r[1]==0 for r in rows)
    print('mode',m,'vs',base,'mean %.4f'%statistics.mean(r[0]for r in rows),'min %.3f %s'%(min(rows)[0],min(rows)[2]),'max %.3f %s'%(max(rows)[0],max(rows)[2]),'abs miss',sum(abs(r[1])for r in rows))
  for k,v in by.items():
    print(k,v[0]['roi_cycles'],' '.join(f"{m}={int(v[m]['roi_cycles'])-int(v[0]['roi_cycles'])}/{int(v[m]['misses'])-int(v[0]['misses'])}"for m in modes if m))
for path in sys.argv[1:]:report(path)
