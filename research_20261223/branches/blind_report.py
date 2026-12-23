from enforce_report import *
modes=['base','anonAny','samePC','diffPC','oppPC','sameY','overlap','disjoint','gh','ghPath','shift','shiftPath','shiftOpp','short']
def compare(files):
 sums=defaultdict(Counter);per=defaultdict(Counter)
 for f in files:
  for r in csv.DictReader(open(f)):
    n=r.pop('trace');m=modes[int(r.pop('mode'))];seed=int(r.pop('seed'))
    d=Counter({k:int(v) for k,v in r.items()});d['net']=d['ref']-d['miss']
    sums[seed,m].update(d);per[seed,m][n]=d['net']
 for (seed,m),d in sorted(sums.items()):
    print('%2d %10s net %+6d/%6d drift %6d denies %6d of %6d writes %6d d%5.2f hits %6d/%6d'%(seed,m,d['net'],d['ref'],d['changed'],d['banned'],d['attempts'],d['written'],d['indexsum']/max(d['written'],1),d['hits'],d['total']))
 return sums,per
if __name__=='__main__':compare(sys.argv[1:])
