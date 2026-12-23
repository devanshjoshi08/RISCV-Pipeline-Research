import csv,sys
for f in sys.argv[1:]:
 rs=list(csv.DictReader(open(f)))
 for mode in sorted(set(r['mode']for r in rs)):
  xs=[r for r in rs if r['mode']==mode]
  fields=list(xs[0])[4:]
  print(f,mode,len(xs),{k:(max if k=='maxage' else sum)(int(r[k]) for r in xs) for k in fields})
  print('nonzero',[(r['name'],r['scalar_before'],r['scalar_usechanged']) for r in xs if int(r['scalar_before'])])
