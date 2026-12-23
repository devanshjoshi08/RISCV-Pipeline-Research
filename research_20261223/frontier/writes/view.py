import csv,sys,statistics
cols='silent d_evki RFOki known silent restore partial full 8Bsec immediate net8B netbyte gain%'.split()
print(' '*18,*(f'{x[:6]:>6s}' for x in cols))
allrows=[]
for r in csv.DictReader(open(sys.argv[1])):
 if r['kb']!=sys.argv[2]:continue
 g=lambda k:int(r[k]);div=lambda k,v:g(k)/max(1,g(v))
 assert not g('badread')
 d=g('dirty');sf=g('sectors');pay=g('misses')+d
 vals=[100*div('same','writes'),d*1000/g('n'),g('rfo')*1000/g('n'),*[100*div(k,'dirty') for k in ['known','silent','restored']],*[100*div(k,'hadstore') for k in ['partial','full']],*[8*div(k,'dirty') for k in ['sectors','nonSilent','netSec']],div('netbytes','dirty'),100*((g('nonSilent')-g('netSec'))/8)/max(1,pay)]
 print(f'{r["name"][:18]:18s}',*(f'{x:6.2f}' for x in vals))
 allrows.append(vals)
if allrows:
 for fn in [statistics.mean,statistics.median]:print(f'{fn.__name__:18s}',*(f'{fn(c):6.2f}' for c in zip(*allrows)))
