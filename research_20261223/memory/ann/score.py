import csv,sys
from collections import defaultdict,Counter
for name in sys.argv[1:]:
 d=defaultdict(Counter)
 for row in csv.DictReader(open(name)):
  if int(row['query'])<8:continue
  key=tuple(int(row[f])for f in ('n','m','build','ef','shift'))
  d[key].update({a:int(b)for a,b in row.items()})
  d[key]['nq']+=1
 for k,c in d.items():
  n=c['nq']
  def one(a):return round(c[a]/n,1)
  def frac(a,b):return round(100*c[a]/max(1,c[b]),1)
  print(k,'queries',n,'pop,admit,vector,edges/query',*(one(a)for a in ('pops','admitted','vectors','edges')))
  print('duplicate%,DM64,DM256,dup first line cold1/cold2%,visit miss1/miss2%',frac('dups','edges'),*(frac(a,'dups')for a in ('dm64','dm256','dupCold1','dupCold2')),frac('meta1','edges'),frac('meta2','edges'))
  print('vector cold1/cold2, list cold1/cold2, visited cold1/cold2, redun cold1/cold2 per q',*(one(a)for a in ('all1','all2','coldlist1','coldlist2','meta1','meta2','dupCold1','dupCold2')))
  print('list cold2 timed counts stock, +pop, admit@8,24, 1,96; unique stock,+pop',*(one(a)for a in ('s8','sp8','a8','s24','sp24','a24','a1','a96','uniqueS','uniqueP')))
  print('early reject%, bytes spared%, norm reject%',frac('distEarly','vectors'),frac('distSkipped','bytes'),frac('distBound','vectors'))
