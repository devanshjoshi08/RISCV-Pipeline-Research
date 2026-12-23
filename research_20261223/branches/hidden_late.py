"""Determine exposure counts from complete fixed-width records only."""
import zlib
from simref import *
with open('hidden_late.csv','w') as f:
  print('name,path,sha256,macros,warmup,roi',file=f)
  rows=list(csv.DictReader((EX/'inputs/gtrace_last.csv').open()))
  assert len(rows)==12
  for r in rows:
    p=EX/'scratch/traces/gtrace_last'/r['path']
    assert sha(p)==r['sha256']
    d=zlib.decompressobj(31)
    stop=6000001*64;count=0
    with p.open('rb') as inp:
      while count<stop and (raw:=inp.read(1<<16)):
        count+=len(d.decompress(raw,stop-count))
    n=count//64-1
    assert 0<n<=6000000
    print(r['name'],r['path'],r['sha256'],n,n//3,n-n//3,sep=',',file=f)
