import csv,sys,itertools
print(' '*24, ' '.join(f'{k:>7}' for k in ('base','late16','late64','late256','late1024','dead','d64','o0','o64')))
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:(r['name'],r['width'],r['merge'],r['kb'])):
 a,w,m,b=key
 if b!=sys.argv[2] or (len(sys.argv)>3 and w!=sys.argv[3]) or (len(sys.argv)>4 and m!=sys.argv[4]):continue
 rows={r['mode']:r for r in items}
 def val(k,f):return int(rows[k][f])*1e3/int(rows[k]['n'])
 def cost(k):return sum(val(k,f) for f in ['read','write'])
 print(f'{a[:18]:18s} {int(w):2d}/{int(m):2d}',*(f'{cost(k):7.1f}' for k in ['phglobal','late16','late64','late256','late1024','oracle_dead','oracle_dead64','oracle_late','oracle_late64']))
