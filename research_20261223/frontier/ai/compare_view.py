import csv,sys,itertools
print(' '*24,'w u d |  fillLRU  ring  guard   pccx   etax   best   lateLRU  ring guard  best  peak')
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:tuple(r[k] for k in ('name','width','kb','ipc','depth'))):
 a,w,b,u,d=key
 if b!=sys.argv[2] or (len(sys.argv)>3 and u!=sys.argv[3]) or (len(sys.argv)>4 and d!=sys.argv[4]):continue
 rows={r['mode']:r for r in items}; r=rows['lru']
 def val(k,f):return int(rows[k][f])*1e3/int(rows[k]['n'])
 def cost(k):return val(k,'cold')+val(k,'pffill')
 def late(k):return val(k,'cold')+val(k,'pflate')
 baselines=['lru','srrip','brrip','pcc','pccx','eta','etax','pccguard','etaguard']
 print(f'{a[:20]:20s} {w:>2} {u} {d} |',*(f'{cost(k):6.1f}' for k in ['lru','ring','ringguard','pccguard','etaguard']),f'{min(cost(k) for k in baselines):6.1f}',*(f'{late(k):6.1f}' for k in ['lru','ring','ringguard']),f'{min(late(k) for k in baselines):6.1f}',r['peak'])
