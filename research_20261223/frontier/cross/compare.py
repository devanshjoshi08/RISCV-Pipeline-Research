import csv,sys,statistics
from pathlib import Path
def rows(path):
 with Path(path).open() as fh:return list(csv.DictReader(fh))
expected={(x['program'],x['mode']):x for x in rows('../../interactions/anchor26.csv') if x['cutoff']=='32' and x['delay']=='32' and x['span']=='64'}
for file in sys.argv[1:] or ['replay32.csv']:
 data=rows(file);mismatches=0
 if file.endswith('32.csv'):
  for r in data:
   for kind,key in [('last','last'),('stride','stride'),('avd','avd'),('cross_value','cross')]:
    other=expected[r['program'],kind];pairs=[('eligible','eligible'),('hit',key),('miss',key+'_bad')]
    if key=='cross':pairs+=[('additional','extra'),('additional_bad','extra_bad'),('fresh','fresh'),('fresh_bad','fresh_bad')]
    for a,b in pairs:
     if r[b]!=other[a]:
      mismatches+=1;print('DIFF',r['program'],b,r[b],other[a])
  print(file,'rows',len(data),'mismatches',mismatches)
 n=sum(int(x['n']) for x in data)
 def summ(key):return sum(int(x[key]) for x in data)
 print(file,'n',n,'eligible',summ('eligible'),'pairs',summ('pairs'),'train',summ('training'))
 for key in data[0].keys():
  if key+'_bad' not in data[0]:continue
  h=summ(key);b=summ(key+'_bad')
  print(f'{key:>18s} {h:8d} {b:7d} {1000*h/n:8.4f} {1000*b/n:8.4f}  median={statistics.median(1000*int(x[key])/int(x["n"]) for x in data):7.3f}')
