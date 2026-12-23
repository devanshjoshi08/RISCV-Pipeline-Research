import csv,sys,statistics
d={}
for r in csv.DictReader(open(sys.argv[1])):
 d.setdefault(r['name'],{})[r["mode"]]=100*int(r['saved'])/int(r['cycles'])
k=list(next(iter(d.values())))
print(' '*24,*(f'{s[:6]:6s}' for s in k))
for name,s in d.items():print(f'{name[:24]:24s}',*(f'{s[i]:6.2f}' for i in k))
for f in statistics.mean,statistics.median:print(f'{f.__name__:24s}',*(f'{f(r[i] for r in d.values()):6.2f}' for i in k))
