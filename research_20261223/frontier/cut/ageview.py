import sys,csv,statistics,collections
rows=[r for r in csv.DictReader(open(sys.argv[1])) if int(r['miss'])>=100 and r['group']==sys.argv[2]]
groups=collections.defaultdict(list)
for r in rows:groups[int(r['permille']),int(r['delay'])].append(r)
print('budget% n     gain capture percent at delays 0,3,4,6,8,12,16,24,32,64 | joint% 0,4,8')
for budget in sorted(set(k[0] for k in groups)):
 def value(delay,num='value',den='gain'):
  rs=groups[budget,delay]
  return statistics.mean(100*int(r[num])/max(1,int(r[den])) for r in rs)
 print(f'{budget/10:4.1f} {len(groups[budget,0]):3d}',*(f'{value(t):5.1f}' for t in [0,3,4,6,8,12,16,24,32,64]),'|',*(f'{value(t,"joint","cycles"):6.2f}' for t in [0,4,8]) if groups[budget,0][0]['joint']!='-1' else [])
