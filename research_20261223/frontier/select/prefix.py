import csv,itertools,statistics,sys
for fn in sys.argv[1:] or ('prefix.csv',):
 rows=list(csv.DictReader(open(fn)))
 print(fn,'T B policy n consumed mac_natural mac_shuffled witness pending bpw bpw16 bpw16perm')
 for t in ('0','1'):
  for b in ('4','16'):
   for p in map(str,range(7)):
    r=[i for i in rows if i['T']==t and i['batch']==b and i['policy']==p]
    if not r:continue
    def mean(k,s='0'):return round(statistics.mean(float(i[k])for i in r if i['permuted']==s),4)
    print(t,b,p,len(r)//2,mean('consumed'),mean('mac'),mean('mac','1'),mean('witness'),max(int(i['pending'])for i in r),mean('bpw'),mean('bpw16'),mean('bpw16','1'))
