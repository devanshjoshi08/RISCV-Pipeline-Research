import csv,sys,itertools
print(' '*24,'w j d i   cov | fillLRU ring  best   late LRU ring  timely    max')
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:tuple(r[k] for k in ('name','width','kb','jitter','depth','issuelearn'))):
 a,w,b,j,d,i=key
 if b!=sys.argv[2] or (len(sys.argv)>3 and w!=sys.argv[3]):continue
 rows={r['mode']:r for r in items}; r=rows['lru']
 def val(k,f):return int(rows[k][f])*1e3/int(rows[k]['n'])
 def cost(k):return val(k,'cold')+val(k,'pffill')
 def late(k):return val(k,'cold')+val(k,'pflate')
 print(f'{a[:20]:20s} {w:>2} {j:>2} {d} {i} {int(r["dual"])/int(r["refs"])*100:5.1f} |',*(f'{cost(k):6.1f}' for k in ['lru','ring']),f'{min(cost(k) for k in ["lru","srrip","brrip"]):6.1f}',*(f'{late(k):6.1f}' for k in ['lru','ring']),f'{val("ring","pftimely"):6.1f}',r['peak'])
