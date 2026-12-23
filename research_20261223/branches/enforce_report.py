from collections import Counter,defaultdict
import statistics as st,csv,sys
def report(files):
 sums=defaultdict(Counter);cases=defaultdict(Counter)
 for f in files:
   for r in csv.DictReader(open(f)):
     n=r.pop('trace');seed=int(r.pop('seed'));mode=int(r.pop('mode'))
     d=Counter({k:int(v) for k,v in r.items()})
     d['net']=d['ref']-d['miss'];sums[seed,mode].update(d)
     cases[seed,mode][n]=d['net']
 for key,s in sorted(sums.items()):
   print(*key,'base %7d net %+6d changed %6d tries %6d mask %6d denied %6d writes %6d depth %.2f'%(s['ref'],s['net'],s['changed'],s['attempts'],s['affected'],s['banned'],s['written'],s['indexsum']/max(1,s['written'])),cases[key].most_common(2) if key[1] else '')
 return sums,cases
if __name__=='__main__':report(sys.argv[1:])
