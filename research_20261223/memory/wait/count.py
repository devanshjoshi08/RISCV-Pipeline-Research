import csv,sys,statistics
from collections import Counter,defaultdict
a=[]
for r in csv.DictReader(open(sys.argv[1])):
    a.append({k:(v if k.startswith(('case','pc','ops')) else int(v))for k,v in r.items()})
original={r['name']:int(r['ex8ready'])for r in csv.DictReader(open('../audit/m5_freq.csv'))if r['intel']=='1'and r['role']=='1'}
totals=Counter(t['case']for t in a);assert all(totals[k]==v for k,v in original.items())
print('all',len(a))
for label,b in [('first',[t for t in a if t['case'] in original]),('other',[t for t in a if t['case'] not in original])]:
 print(label,len(b))
 for k,select in [('distinct',lambda r:r['pcA']!=r['pcB']),('plain',lambda r:not r['rmw'] and r['regularA'] and r['regularB'] and not r['calls']),('noread',lambda r:not r['cross']),('64',lambda r:r['span']<=64),('mapped',lambda r:r['active']>=0),('samebase',lambda r:r['base'])]:
    b=[r for r in b if select(r)]
    print(k,len(b),'exact',sum(r['exact']for r in b),Counter(r['case'][:3]for r in b).most_common(4))
groups=defaultdict(list)
for r in a:groups[r['case'],r['pcA'],r['pcB'],r['pcL']].append(r)
print('count total case first PC second PC load PC span gap late active width2 exact rmw cross branches calls base sp regA regB firstSame')
for k,a in sorted(groups.items(),key=lambda e:-len(e[1]))[:26]:
 print(len(a),a[0]['total'],*k,*[int(statistics.median(x[label]for x in a))for label in 'span gap late active otherWidth exact rmw cross branches calls base sp regularA regularB firstSame'.split()])
