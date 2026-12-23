import csv,sys,statistics
refs={}
for dataset in ['cbp0_0','spec26']:
 for row in csv.DictReader(open('../../branches/replay-'+dataset+'-64-64-0-0.csv')):
  if row['mode']=='same' and row['guard']=='0':refs[row['name']]=int(row['miss'])
rows=list(csv.DictReader(open(sys.argv[1])))
values=[]
print('name              MPKI  age  cost  @r+2 zero% late% l0% expose%  singles%   all%')
for r in rows:
 n=r['name'];f=lambda k:int(r[k]);m=f('miss')
 assert n not in refs or refs[n]-m in (0,1),(n,refs[n],m)
 if m<100:continue
 ar=[1000*m/f('n'),*[f(k)/m for k in ['res','cost','delayed']],100*f('zero')/m,100*f('late')/m,100*f('latezero')/max(1,f('late')),100*f('exposed')/m,*[100*f(k)/f('cycles') for k in ['cost','saved']]]
 print(f'{n[:16]:16s}',*(f'{x:5.1f}' for x in ar))
 values.append(ar)
for fn in [statistics.mean,statistics.median]:
 print(f'{fn.__name__:16s}',*(f'{fn(v):5.1f}' for v in zip(*values)))
