from pathlib import Path
import csv,sys,statistics
from collections import defaultdict
primary={r['program']:r for r in csv.DictReader(open('replay32.csv'))}
def inspect(file):
 groups=defaultdict(list)
 for row in csv.DictReader(open(file)):
  mode=row['mode']; groups[mode].append(row)
  if mode=='fixed':
   orig=primary[row['program']]
   for key in ['eligible','base','base_bad','cross','cross_bad','extra','extra_bad','fresh','fresh_bad','pairs']:
    assert row[key]==orig[key],(row['program'],key,row[key],orig[key])
   for key,other in [('updates','training'),('over_plain','over_global'),('over_plain_bad','over_global_bad')]:
    assert row[key]==orig[other],(row['program'],key,row[key],orig[other])
  if mode!='fixed' and mode!='place':assert row['wait_zero']==row['wait_zero_bad']=='0'
  if mode=='commit':assert row['held']==row['held_bad']=='0'
  if mode=='place':assert row['wait_zero']==row['use_placeholder']
 for mode,rows in groups.items():
  val=lambda key:sum(int(r[key]) for r in rows)
  n=val('n')
  print(f'{file} {mode} {len(rows)} programs {n:,} measured meanlag={sum(float(r["mean_lag"])*int(r["eligible"]) for r in rows)/val("eligible"):.2f} updates/macro={val("updates")/n:.2f}')
  for key in rows[0]:
   if key+'_bad' not in rows[0]:continue
   h=val(key);b=val(key+'_bad')
   print(f'{key:>20s} {h:9d} {b:7d} {1000*h/n:8.4f} {1000*b/n:8.4f} med={statistics.median(1000*int(x[key])/int(x["n"]) for x in rows):7.3f} wk={sum(1000*int(r[key])>int(r["n"]) for r in rows)}')
if __name__=='__main__':
 for f in sys.argv[1:] or ['timing.csv']:inspect(f)
