from collections import Counter,defaultdict
import csv,sys,gzip
def report(prefix):
 totals=defaultdict(Counter);by=defaultdict(Counter)
 for r in csv.DictReader(open(prefix+'-summary.csv')):
    name,m=map(r.pop,['name','model']);case,t=name.split('.')
    c=Counter({k:int(v) for k,v in r.items()});c['net']=c['wins']-c['losses']
    totals[m,t].update(c);by[case,t][m]=c['net']
 print('misses',totals['last','0']['base'])
 print('model unrestricted source_fetch+2 source_execute+lag')
 for m,t in totals:
    if t=='0':print(m,*[totals[m,z]['net'] for z in '012'])
 print('source_execute+lag')
 for (n,t),c in by.items():
    if t=='2':print(n,c['last'],c['self_plus'],c['self_adjacent'],c['full_change'],c['full_change']-c['self_adjacent'])
 group=defaultdict(Counter)
 for r in csv.DictReader(gzip.open(prefix+'.csv.gz','rt')):
    c,t=r['name'].split('.')
    if r['model']!='changing' or t!='2':continue
    k=c.split('_')[0],r['pc'],r['source']
    group[k].update({'net':2*int(r['win'])-1,'n':1,'novel':int(r['unseen']),'novelnet':(2*int(r['win'])-1)*int(r['unseen'])})
 print('top pairs')
 for k,v in sorted(group.items(),key=lambda x:-x[1]['net'])[:10]:print(*k,dict(v))
 return totals,by
if __name__=='__main__':
 for p in sys.argv[1:]:report(p)
