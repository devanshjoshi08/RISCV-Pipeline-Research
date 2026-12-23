from pathlib import Path
import csv,sys,statistics
rows=list(csv.DictReader(open(sys.argv[1])))
refs={}
for dataset in ['spec26','cbp0_0']:
 for row in csv.DictReader(open('../../branches/replay-'+dataset+'-64-64-0-0.csv')):
  if row['mode']=='same' and row['guard']=='0':refs[row['name']]=int(row['miss'])
def table(width=4,hidden=8):
 items=[r for r in rows if int(r['width'])==int(width) and int(r['hidden'])==int(hidden)]
 print('name           p95/99/max   >16% >32% shared depmiss  older   0/1/2/4/8 cp penalty FWD     0/1/2/4/8 cp penalty BI')
 for r in items:
  if r['slots']!='0':continue
  n=r['name'];num=lambda k:int(r[k]);pct=lambda a,b:num(a)/max(1,num(b))*100
  assert n not in refs or refs[n]==num('miss'),(n,refs[n],num('miss'))
  same=[k for k in items if k['name']==n and int(k['slots'])<16]
  print(f'{n[:14]:14s} {num("p95"):3d}/{num("p99"):2d}/{num("peak"):3d} {pct("over16","cond"):5.1f} {pct("over32","cond"):5.1f} {pct("same","other"):5.1f} {pct("missdep","miss"):5.1f} {num("older")/max(num("miss"),1):6.1f}',*(f'{int(k[p])/num("cycles")*100:4.1f}' for p in ['lostf','lostb'] for k in same))
if __name__=='__main__':table(*sys.argv[2:])
