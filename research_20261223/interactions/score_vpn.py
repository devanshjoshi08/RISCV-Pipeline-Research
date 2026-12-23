import csv,sys,statistics,collections
def score(path):
 a=collections.defaultdict(collections.Counter)
 p=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
  s=collections.Counter({k:int(v) for k,v in r.items() if v.isdecimal()})
  a[r['policy']].update(s);p[r['program']][r['policy']]=s
 def stat(p,k,q='none'):return 100*(1-p[k]['cycles']/p[q]['cycles'])
 keys='selected early full timelywalk indep fresh storesrc mapped wrongline'.split()
 print(path,len(p),'programs. miss/walk per KI',*[round(1000*a['none'][k]/a['none']['roi'],4) for k in ('miss','walks')])
 print('mode mean% median% inc% pooled%',*keys)
 for k,v in a.items():
  dx=[stat(r,k) for r in p.values()]
  extra=statistics.mean(stat(r,k,'easy' if k=='plus' else 'easynear' if k=='plusnear' else 'none') for r in p.values())
  print(k,round(statistics.mean(dx),4),round(statistics.median(dx),4),round(extra,4),round(stat(a,k),4),*[round(1000*v[x]/v['roi'],4) for x in keys])
 print('program','miss walks','ideal value easynear plusnear increment')
 for pr,r in p.items():
  s=r['none']
  print(pr,*[round(1000*s[k]/s['roi'],3) for k in ('miss','walks')],*[round(stat(r,k),3) for k in ('ideal','value','easynear','plusnear')],round(stat(r,'plusnear','easynear'),4))
if __name__=='__main__':
 for x in sys.argv[1:]:score(x)
