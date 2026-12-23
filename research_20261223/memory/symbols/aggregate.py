import csv,sys
for f in sys.argv[1:]:
 rows=list(csv.DictReader(open(f)))
 print(f,{k:sum(int(r[k]) for r in rows) for k in rows[0] if k not in ['trace','writer']})
