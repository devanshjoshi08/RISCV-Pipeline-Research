import csv,sys,statistics
print(' ' * 17,'  store  unit  stable rmw  +non0  paired ref close128 both short exact pair 1-bit')
data=[]
for r in csv.DictReader(open(sys.argv[1])):
 if r['pc']!='0':continue
 get=lambda k:int(r[k])
 values=[1000*get(k)/get('n') for k in ['stores','unit','stable','rmw','adjusted','pair','ref','pair128','both','st32','adjacent','no_rd','onebit']]
 data.append(values)
 print(f'{r["name"][:17]:17s}',*(f'{x:5.1f}' for x in values))
for fn in [statistics.mean,statistics.median]:print(f'{fn.__name__:17s}',*(f'{fn(c):5.1f}' for c in zip(*data)))
