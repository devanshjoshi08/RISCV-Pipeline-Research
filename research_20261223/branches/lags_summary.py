from pathlib import Path
from lags_report import modes
import csv
root=Path(__file__).resolve().parent
panel={(r['dataset'],r['case']):r for r in csv.DictReader(open(root/'panel.csv'))}
def read(prefix,label):
 d={}
 for f in root.glob(f'{prefix}-{label}-0-*.csv'):
  ds=f.stem.split('-')[-1]
  for r in csv.DictReader(f.open()):
    key=ds,r['trace'];assert r['ref']==panel[key]['ref']
    d.setdefault(key,{})[int(r['mode'])]=r
 return d
def main():
 pilot=read('lags','P');blind=read('blind','P');extra=read('lags','X')
 for key,z in pilot.items():
   for col in ['miss','changed','attempts','affected','banned','written','indexsum']:
      assert z[11][col]==blind[key][10][col],(key,col)
 allr={**pilot,**extra};cols=(1,2,5,13)
 for scope,group in [('P',pilot),('X',extra),('total',allr)]+[(ds,{k:v for k,v in allr.items()if k[0]==ds}) for ds in sorted({k[0]for k in allr})]:
   base=sum(int(g[0]['ref']) for g in group.values())
   print(scope,len(group),'reference',base,{modes[i]:base-sum(int(g[i]['miss']) for g in group.values()) for i in cols})
 if len(allr)==72:
   with (root/'lags_summary.csv').open('w')as f:
      print('dataset,case,ref,compact,anonAny,'+','.join(modes[i]for i in cols),file=f)
      for key,g in allr.items():
         r=panel[key]
         print(*key,r['ref'],r['compact'],r['anonAny'],*(int(r['ref'])-int(g[i]['miss']) for i in cols),sep=',',file=f)
if __name__=='__main__':main()
