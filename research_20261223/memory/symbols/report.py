import csv,sys,statistics
for f in sys.argv[1:]:
 rows=list(csv.DictReader(open(f)))
 by={k:[r for r in rows if r['mode']==k] for k in dict.fromkeys(r['mode'] for r in rows)}
 print(f,'mode,gain_no,gain_path,sym,extra,unique,extra32,gpr')
 for m,vals in by.items():
  def delta(b):
   xs=[100*(1-int(x['cycles'])/int(y['cycles'])) for x,y in zip(vals,by[b])]
   return f"{statistics.mean(xs):.4f} [{min(xs):.3f},{max(xs):.3f}]"
  def s(k):return sum(int(r[k]) for r in vals)
  print(m,delta('none'),delta('path_clean'),*(s('sym_'+k) for k in ('hit','extra','unique','window','gpr')))
