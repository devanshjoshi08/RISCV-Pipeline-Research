import csv,sys,itertools
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:(r['name'],r['width'],r['merge'],r['kb'])):
 a,w,m,b=key
 if b!=sys.argv[2] or (len(sys.argv)>3 and w!=sys.argv[3]) or (len(sys.argv)>4 and m!=sys.argv[4]):continue
 rows={r['mode']:r for r in items}
 def val(k,f):return int(rows[k][f])*1e3/int(rows[k]['n'])
 def cost(k):return sum(val(k,f) for f in ['read','write'])
 best=min((cost(k),k) for k in rows if k.startswith('p'))
 print(f'{a[:24]:24s} {int(w):2d}/{int(m):2d}',*(f'{cost(k):5.1f}' for k in ['lru','full_lru','opt','full_opt','pc','ph','phsmooth','phglobal','phglobal_nobypass']),f'b{best[0]:.1f} {best[1]}',f'w{val("lru","write"):.1f} d{val("lru","dirty"):.1f}')
