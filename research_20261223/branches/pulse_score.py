from collections import Counter,defaultdict
import csv,sys
def show(path):
    a=defaultdict(list)
    for r in csv.DictReader(open(path)):a[r['rule']].append(r)
    print(path)
    print('rule nwin/w ng net high raw uncov best bestpc')
    for k,b in a.items():
       largest=max(b,key=lambda r:int(r['best']))
       print(k,f"{sum(int(r['net'])>0 for r in b)}/{len(b)}",*[sum(int(r[f])for r in b)for f in ('ng','net','high','raw')],sum(int(r['net'])-int(r['best']) for r in b),largest['best'],largest['pc'])
if __name__=='__main__':
 for path in sys.argv[1:]or ['pulse_P.csv']:show(path)
