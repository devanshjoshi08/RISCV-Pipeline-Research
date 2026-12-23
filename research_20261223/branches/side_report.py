from enforce_report import *
modes=['base','small','large','anonOpp','anonAny','raw','same','d50','d75','random25','rawBank','period','write','sham','penalty','weaken']
def compare(files):
 sums=defaultdict(Counter);per=defaultdict(Counter)
 for f in files:
  for r in csv.DictReader(open(f)):
    n=r.pop('trace');m=modes[int(r.pop('mode'))];seed=int(r.pop('seed'))
    d=Counter({k:int(v) for k,v in r.items()});d['net']=d['ref']-d['miss']
    sums[seed,m].update(d);per[seed,m][n]=d['net']
 for (seed,m),d in sorted(sums.items()):
    print('%2d %10s net %+6d/%6d drift %6d denies %6d of %6d writes %6d d%5.2f sw %6d sp %6d su %6d resets %3d'%(seed,m,d['net'],d['ref'],d['changed'],d['banned'],d['attempts'],d['written'],d['indexsum']/max(d['written'],1),d['sw'],d['sp'],d['su'],d['resets']))
 return sums,per
if __name__=='__main__':compare(sys.argv[1:])
