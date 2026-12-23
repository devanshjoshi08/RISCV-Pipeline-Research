import csv,statistics,sys
sel=int(sys.argv[2]) if len(sys.argv)>2 else 1
d={}
for r in csv.DictReader(open(sys.argv[1])):
 if int(r['lag'])!=sel: continue
 d.setdefault(r['name'],{})[r['mode']]=r
k=list(next(iter(d.values())))
print(' '*24,*(f'{s[:6]:6s}' for s in k),'hits  wrong  time  early  ops%')
arr=[]
for name,rows in d.items():
 scores=[100*int(s['saved'])/int(s['cycles']) for s in rows.values()]
 h=rows['hot'];g=lambda i:int(h[i]);x=scores+[g('offered'),g('wrong'),g('fast'),g('early'),100*g('ops')/g('n')]
 print(f'{name[:24]:24s}',*(f'{a:6.2f}' for a in x))
 arr.append(x)
for f in statistics.mean,statistics.median:print(f'{f.__name__:24s}',*(f'{f(v):6.2f}' for v in zip(*arr)))
