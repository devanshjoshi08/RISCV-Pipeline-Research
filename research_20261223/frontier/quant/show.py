import csv,statistics,sys
keys=['solved','mean','rawbpw','zip_local','ztail_local','zip_direct','zip15_direct','packed_same','solved_pages']
print('file',*keys,'range over rank')
for path in sys.argv[1:]:
 d=list(csv.DictReader(open(path)))
 print(path,*[round(statistics.mean(float(r[k])for r in d),4) for k in keys],*[sum(int(r[k])for r in d)for k in ['range','over','rank']])
