import csv,itertools
q=list(csv.DictReader(open('packed.csv')))
for exit in ('late','early'):
 print(exit,'scope B width rows cond/joint, ideal and best blind, p16, p32, p64. cut32/64 emitted fraction, p32 ratio cut/cond and cond/joint')
 for scope,b,w in itertools.product((1,2),(1,4,8),(2,4)):
  rows=[r for r in q if r['exit']==exit and int(r['scope'])==scope and int(r['width'])==w and int(r['batch'])==b]
  def agg(mode,k,cap=0):return sum(int(r[k]) for r in rows if r['mode']==mode and int(r['cap'])==cap)
  print(scope,b,w,*[tuple(agg(m,k)for m in ('cond','joint','ideal'))+(min(agg('blind',k,j)for j in(16,32,64)),)for k in ('head','tile16','tile32','tile64')],*[tuple(round(a,3)for a in [agg('cut','emitted',z)/agg('cut','needed',z),agg('cut','tile32',z)/agg('cutcond','tile32',z),agg('cutcond','tile32',z)/agg('cutjoint','tile32',z)])for z in(32,64)])
