import csv,itertools,sys
for key,items in itertools.groupby(csv.DictReader(open(sys.argv[1])),lambda r:r['name']):
 rows=list(items)
 total=rows[0];get=lambda k:int(total[k]);loads=get('loads')
 print(f'{key[:30]:30s} {loads/get("n"):.2f} ld {get("stores")/get("n"):.3f} st {get("high"):3d} hi {get("sites"):4d} pc',*(f'{100*get(k)/loads:5.1f}' for k in ['l0m','l1m','l2m','l3m','stride','repeat','long_periodic','repeat_miss']),'hot',*(f'{r["delta"]}@{r["period"]}:{int(r["periodc"])/max(int(r["loads"]),1):.2f}' for r in rows[1:5]))
