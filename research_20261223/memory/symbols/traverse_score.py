import csv,sys
for f in sys.argv[1:]:
 vals=list(csv.DictReader(open(f)))
 base={}
 for v in vals:
   if v['policy']=='0':base[v['config']]=v
 print(f)
 for x in vals:
   k=x['config']
   if k not in base:continue
   b=base[k]
   cast=lambda m:int(x[m])
   delta=lambda m:cast(m)-int(b[m])
   print(k,x['policy'],x['attempts'],cast('attempts')-cast('correct'),delta('target_miss'),delta('misses'),delta('roi_cycles'),round(delta('roi_cycles')*100/int(b['roi_cycles']),3))
