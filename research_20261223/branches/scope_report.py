from collections import Counter,defaultdict
import csv,sys
def report(path):
 groups=defaultdict(list)
 for r in csv.DictReader(open(path)):
    groups[int(r['mode'])].append(Counter({k:int(v)for k,v in r.items()if k not in ('trace','digest')}))
 print(path)
 print('mode N ref miss saved nwin changed trigger hit dropped one span')
 for m,b in groups.items():
    z=sum(b,Counter());print(m,z['total'],z['ref'],z['miss'],z['ref']-z['miss'],sum(a['ref']>a['miss'] for a in b),*[z[k]for k in 'changed triggers hits dropped one span'.split()])
if __name__=='__main__':
 for f in sys.argv[1:]or ['scope_P.csv']:report(f)
