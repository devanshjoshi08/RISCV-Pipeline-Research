import csv,sys,collections,statistics
def score(path):
 a=collections.defaultdict(collections.Counter)
 p=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
  s=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
  g=r['mode'];a[g].update(s);p[r['program']][g]=s
 keys='good bad early early_miss direct transitive other stores equal changed'.split()
 print(path,len(p),'mean% median% pooled%',*keys)
 for k,v in a.items():
  dx=[100*(1-r[k]['cycles']/r[k]['ref']) for r in p.values()]
  print(k,round(statistics.mean(dx),4),round(statistics.median(dx),4),round(100*(1-v['cycles']/v['ref']),4),*[round(1000*v[z]/v['roi'],4) for z in keys])
 tags='zero near64 full direct transitive other prior4 ord1 ord4 pick1 pick4'.split()
 print('program',*tags)
 for pr,r in p.items():
  print(pr,*[round(100*(1-r[k]['cycles']/r[k]['ref']),3) for k in tags])
if __name__=='__main__':
 for x in sys.argv[1:]:score(x)
