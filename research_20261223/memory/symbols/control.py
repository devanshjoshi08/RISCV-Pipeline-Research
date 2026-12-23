from visit import run
fields='n miss proj node known rank rec_bad emit fix break saved'.split()
print('cap,edges,lag,mode,'+','.join(fields))
for cap,ec in [(16,32),(64,64)]:
 for lag in (32,64,128):
  for mode in ('stale','clear','occupied','quiet','quiet8','earliest','tree','recent','conservative','carry'):
    x=run(cap,'R',lag,mode,edgecap=ec)
    print(cap,ec,lag,mode,*(x[k] for k in fields),sep=',',flush=True)
