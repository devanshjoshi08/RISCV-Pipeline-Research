import csv,sys,statistics
for p in sys.argv[1:]:
 rows=list(csv.DictReader(open(p)))
 if not rows or not 'prior8_svc' in rows[0]:continue
 def value(r):
    x=lambda k:int(r[k])
    ratio=lambda a,b:100*x(a)/max(1,x(b))
    return [ratio('age8_svc','prior8_svc'),ratio('age16_svc','prior16_svc'),*(x(k+'_max') for k in ['early8','prior8','age8','early16','prior16','age16']),ratio('dw8xc_ops','dcount8xc_ops'),ratio('dw8xc_conflict','dw8xc_ops'),ratio('dcount8xc_conflict','dcount8xc_ops'),ratio('sr16seq_conflict','sr16seq_ops')]
 print(p,'age/prev service pct x8/x16; early, prior, age worst wait x8/x16; write ratio pct, rank/counter/serial conflicts pct')
 def line(k,ys):print(k.ljust(20),*(f'{v:5.1f}' for v in ys))
 for r in rows:
    if 'media' in r['trace'] or '777' in r['trace'] or int(r['age16_max'])>80:line(r['trace'],value(r))
 words=[value(r) for r in rows if int(r['prior8_svc'])>0]
 line('mean nonzero',map(statistics.mean,zip(*words)))
 print('aggregate service',*(round(100*sum(int(r[f'age{w}_svc']) for r in rows)/sum(int(r[f'prior{w}_svc']) for r in rows),2) for w in [8,16,32]))
