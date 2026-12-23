import csv,statistics,subprocess,time
from pathlib import Path
def test(seed,n,parameters):
 t=time.monotonic()
 result=subprocess.run(['./waiter',str(seed),str(n),*map(str,parameters)],capture_output=True,check=True,timeout=22)
 path=Path(f'run{seed}.csv');path.write_bytes(result.stdout)
 print(seed,time.monotonic()-t,flush=True)
 return list(csv.DictReader(open(path)))
a=[]
for seed in [84337,911122,348011]:a.extend(test(seed,10,[]))
selected=[]
for n in [24,44,56,112]:
 for k in ['small','large']:
  rows=[z for z in a if z['steps']==str(n) and z['pattern']==k]
  levels=sorted(set(int(float(z['wait']))for z in rows))
  med=[(statistics.median(float(z['ns'])for z in rows if float(z['wait'])==v),v)for v in levels]
  selected.append(min(med)[1]);print(n,k,med,flush=True)
print('selected',selected,flush=True)
for seed in [474021,773321,578912,150865]:
 test(seed,12,selected)
