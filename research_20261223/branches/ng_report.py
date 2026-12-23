from ng_run import modes
from collections import Counter,defaultdict
import csv,statistics as st,sys
def report(files):
 sums=defaultdict(Counter);per=defaultdict(Counter)
 for f in files:
  for r in csv.DictReader(open(f)):
    n=r.pop('trace');m=modes[int(r.pop('mode'))];seed=int(r.pop('seed'))
    del r['digest']
    d=Counter({k:int(v) for k,v in r.items()})
    d['net']=d['ref']-d['miss'];sums[seed,m].update(d);per[seed,m][n]=d['net']
 for (seed,m),d in sorted(sums.items()):
    print('%2d %10s net %+6d/%6d drift %6d vetoes %6d attempts %6d writes %6d depth %5.2f'%(seed,m,d['net'],d['ref'],d['changed'],d['banned'],d['attempts'],d['writes'],d['depthsum']/max(d['writes'],1)))
 return sums,per
if __name__=='__main__':report(sys.argv[1:])
