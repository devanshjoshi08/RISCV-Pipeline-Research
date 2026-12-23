from pathlib import Path
from collections import Counter,defaultdict
from blind_report import modes
import csv
base=Path(__file__).resolve().parent
def read(label):
 out={}
 for p in sorted(base.glob(f'blind-{label}-0-*.csv')):
   ds=p.stem.split('-')[-1]
   for r in csv.DictReader(p.open()):
     key=ds,r['trace'];m=modes[int(r['mode'])]
     d=out.setdefault(key,{})
     d[m]=r
 return out
def report():
 panel={(r['dataset'],r['case']):r for r in csv.DictReader((base/'panel.csv').open())}
 p=read('P');x=read('X')
 allr={**p,**x}
 for scope,group in [('P',p),('X',x),('total',allr)]+[(ds,{k:v for k,v in allr.items()if k[0]==ds}) for ds in sorted({k[0]for k in allr})]:
   t=Counter()
   for k,d in group.items():
      r=panel[k];v=int(r['ref'])
      assert int(d['base']['miss'])==v
      t['ref']+=v
      for m in ('oppPC','gh','shift','shiftOpp'):t[m]+=v-int(d[m]['miss'])
      for m in ('rawBank','anonAny','compact'):t[m]+=int(r[m])
      t['identical']+=v-int(d['oppPC']['miss'])==int(r['rawBank'])
   print(scope,len(group),dict(t))
 if len(allr)<72:return
 with (base/'blind_summary.csv').open('w')as f:
   print('dataset,case,ref,rawBank,anonAny,compact,oppPC,gh,shift,shiftOpp',file=f)
   for k,d in allr.items():
      r=panel[k];v=int(r['ref'])
      print(*k,v,*(r[m] for m in ('rawBank','anonAny','compact')),*(v-int(d[m]['miss']) for m in ('oppPC','gh','shift','shiftOpp')),sep=',',file=f)
if __name__=='__main__':report()
