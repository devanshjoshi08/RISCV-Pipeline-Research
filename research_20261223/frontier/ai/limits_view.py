import csv,sys
print(' ' * 24, ' '.join(f'{k:>6}' for k in ['lru','srrip','brrip','lip','belady','opt','ship','mru']))
for r in csv.DictReader(open(sys.argv[1])):
 if r['kb']!=sys.argv[2]:continue
 print(r['name'][:18].ljust(18),r['width'].rjust(2),r['kb'],*(f'{(int(r[k+"_r"])+int(r[k+"_w"]))*1e3/int(r["n"]):6.1f}' for k in ['lru','srrip','brrip','lip','belady','opt','ship','mru']))
