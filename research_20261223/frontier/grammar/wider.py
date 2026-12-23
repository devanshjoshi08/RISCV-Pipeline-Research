from forced import *
out=csv.writer(sys.stdout)
out.writerow('model,scope,N,slots,policy,emitted,waves,tiles,normalized,gap99,gapmax,span'.split(','))
for name in sys.argv[1:]:
 d,V,T=read(name)
 for scope,group in [('all',sum(d.values(),[])),('bfcl',d['BFCL'])]:
  docs=group.copy();random.Random(5147).shuffle(docs)
  N=8
  for cap in [8,9,10,12,16,24,40]:
   for mode in ['age','fwd','cluster']:
    row=replay(docs,V,T,cap,N,mode)
    row[3]*=N/cap
    out.writerow([name,scope,N,cap,mode,*row])
