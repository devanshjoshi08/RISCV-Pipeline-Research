import csv,sys,statistics,collections
def rows(path):
 d=collections.defaultdict(dict)
 for r in csv.DictReader(open(path)):
    m=r['policy']
    v={k:int(s) if s.isdecimal() else s for k,s in r.items()}
    v['cost']=v['read']+v['write']
    v['traffic']=v['cost']+v['dirty']
    d[r['case'],v['kb'],v['split']][m]=v
 return list(d.values())
def gain(r,p='stream16',x='lru',metric='cost'):
 return 100*(1-r[p][metric]/r[x][metric])
def summary(g):
 assert g
 v=[]
 for p in ('mru16','stream16','streamlru','single16','evict_a','evict_w','lifo16','opt'):
    vals=[gain(r,p) for r in g]
    v.append(statistics.mean(vals))
 print(len(g),round(100*statistics.mean(r['lru']['dual']/r['lru']['refs'] for r in g),1),
       *[round(i,2) for i in v],sum(gain(r)>1 for r in g),sum(gain(r)<-1 for r in g),round(statistics.median(gain(r) for r in g),2),round(max(gain(r) for r in g),2))
def show(path):
 s=rows(path)
 print(path,'count dual% mean% MRU dual dLRU single evictA evictW LIFO OPT win>1 loss>1 median% best%')
 for kb in [32,64]:
    g=[r for r in s if r['lru']['kb']==kb]
    print(kb,'all',end=' ');summary(g)
    for mr,nr in sorted(set((r['lru']['mr'],r['lru']['nr']) for r in g)):
       print(kb,f'{mr}x{nr}',end=' ');summary([r for r in g if (r['lru']['mr'],r['lru']['nr'])==(mr,nr)])
 print('top configs','case m n k mr nr nc order kb split dual% stream single opt')
 for r in sorted(s,key=lambda r:-gain(r))[:5]:
    a=r['lru'];print(*[a[k] for k in 'case m n k mr nr nc order kb split'.split()],round(100*a['dual']/a['refs'],1),*[round(gain(r,p),2) for p in ('stream16','single16','opt')])
if __name__=='__main__':
 for f in sys.argv[1:]:show(f)
