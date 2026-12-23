import csv,statistics,itertools,sys
for f in sys.argv[1:] or ['screen.csv']:
 print(f,'tag bits T match radius unrefined incumbent oracle bpw')
 d=list(csv.DictReader(open(f)))
 keys=lambda x:(x['scheme'],int(x['bits']),int(x['T']))
 for (name,bits,t),g in itertools.groupby(sorted(d,key=keys),keys):
  rows=list(g);means=[statistics.mean(float(r[k])for r in rows)for k in ['match','meanradius','unrefined','incumbent','oracle']]
  print(name,bits,t,*[round(v,4)for v in means[:2]],*[round(v/49152,5)for v in means[2:]],round(bits+16*means[3]/49152,3))
