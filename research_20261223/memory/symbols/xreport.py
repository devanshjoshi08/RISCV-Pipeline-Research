import csv,sys,statistics
for filenames in sys.argv[1:]:
 rows=list(csv.DictReader(open(filenames)))
 for setup in sorted(set(r['setup'] for r in rows)):
  print(filenames,setup)
  by={k:[r for r in rows if r['policy']==k and r['setup']==setup] for k in dict.fromkeys(r['policy'] for r in rows)}
  for m,vals in by.items():
   def s(k):return sum(int(r[k])for r in vals)
   ref='5' if m=='6' else '1' if m in ['2','3','4'] else '0'
   if not ref in by:continue
   xs=[100*(1-int(x['cycles'])/int(y['cycles']))for x,y in zip(vals,by[ref])]
   print(m,ref,'%.4f [%.3f,%.3f] %s'%(statistics.mean(xs),min(xs),max(xs),vals[xs.index(max(xs))]['trace']),*(s(k)for k in ['bypass','extra','nonsp','extn','unique']))
