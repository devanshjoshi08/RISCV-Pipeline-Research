import csv,statistics,sys
keys='bpw spill escape aligned32 aligned64 aligned128 aligned256 aligned512 aligned1024 aligned2048 aligned4096 oracle128 oracle256'.split()
for path in sys.argv[1:]or ['access_bf16.csv','access_held.csv']:
 print(path,*keys)
 data=list(csv.DictReader(open(path)))
 for mode in dict.fromkeys(r['mode']for r in data):
  rows=[r for r in data if r['mode']==mode]
  print(mode,*[round(statistics.mean(float(r[k])for r in rows),4)for k in keys])
