import csv,statistics,sys
keys=['solve','packed','zip12','localzip','zipdesired','direct','packeddirect','zip12direct']
print('file',*keys,'range over rank')
for path in sys.argv[1:]:
 d=list(csv.DictReader(open(path)))
 print(path,*[round(statistics.mean(float(r[k])for r in d),5) for k in keys],*[sum(int(r[k])for r in d)for k in ['outsider','cap','linear']])
