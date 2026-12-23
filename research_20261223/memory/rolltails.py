from pathlib import Path
import csv,sys,statistics
for path in sys.argv[1:]:
 rows=list(csv.DictReader(open(path)))
 def metric(r):
    x=lambda k:int(r[k])
    b=lambda k,L='ld':100*x(k)/max(1,x(L))
    t=lambda k:b(k+'_conflict',k+'_ops')
    return [b('slow'),*(b(k,'slow_pieces') for k in ['partial','older_hit','overshadow','diff_page','same_word','no_old']),*(x(k)/max(1,x('slow')) for k in ['upper_distance','suffix_distance']),*(x(k+'_max') for k in ['all8','age8','age16','age32','full_cam','filter_cam']),*(t(k) for k in ['dr8','dr8c','dr8x','dr16x','dw8x','dcount8x','sr8','sr16'])]
 if not rows:continue
 l=['slow%','partial','hit','younger_hit','alias','lane','no_old','Dall','Dmin','all8','bound8','bound16','bound32','port1','bloom1','idx8','idx8b','idx8xor','idx16xor','upd8','cnt8','sq8','sq16']
 print(path,*l)
 def show(k,y):print(k.ljust(22),*(f'{v:4.1f}' for v in y))
 for r in rows:
    if 'media' in r['trace'] or 'infra' in r['trace'] or '777' in r['trace'] or int(r['age16_max'])>70:show(r['trace'],metric(r))
 show('equal-window',map(statistics.mean,zip(*map(metric,rows))))
