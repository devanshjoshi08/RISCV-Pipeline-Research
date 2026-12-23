import csv,sys
for f in sys.argv[1:]:
 print(f,'name algo stride cache miss base update first delta_delay exact_seen tags bloom abc static')
 for row in csv.DictReader(open(f)):
    if row['miss']!='1':continue
    n=row.pop('name');a=row.pop('algo');r={k:int(v) for k,v in row.items()}
    print(n[:4],a,r['width'],r['cache'],r['queries'],r['errors'],r['updates'],r['first'],*[r[k+'_fix']-r[k+'_break'] for k in ('delay','seen','tags','bloom','abc','update')])
