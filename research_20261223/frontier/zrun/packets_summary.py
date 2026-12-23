import csv,sys
rows=list(csv.DictReader(open(sys.argv[1])))
out=csv.writer(sys.stdout)
out.writerow('name lv all_strict all_partial all_depth4 local_strict local_partial local_depth4 fail_per_copy'.split())
for key in dict.fromkeys((r['name'],r['level'])for r in rows):
 a={(r['mode'],r['policy'],r['depth']):r for r in rows if (r['name'],r['level'])==key and r['power']=='7'}
 r=a['1','1','4']
 out.writerow([*key,*[round(float(a[m,q,d]['total_speed']),3)for m,q,d in ('001','011','014','101','111','114')],round(int(r['retries'])/int(r['pending']),2)])
