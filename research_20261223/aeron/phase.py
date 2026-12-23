import csv,sys
from statistics import median as med
from collections import defaultdict
delta=defaultdict(dict)
for file in sys.argv[1:]:
 for z in csv.DictReader(open(file)):
    k=(int(z['stream']),int(z['work']),int(z['offset']),0 if z['side']=='0' else 1)
    delta[k][file,z['trial'],z['side'],z['delay'],int(z['payload'])]=float(z['first_ns'])
print('stream work offset follower n packed_t packed_minus_pad72 packed_minus_pad96')
for k,t in sorted(delta.items()):
 keys=[a[:4]for a in t if a[4]==64]
 print(*k,len(keys),round(med(t[a+(64,)]for a in keys),2),*[round(med(t[a+(64,)]-t[a+(j,)]for a in keys),2)for j in (72,96)])
