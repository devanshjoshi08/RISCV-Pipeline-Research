from collections import defaultdict,Counter
import csv
def totals(path='rejoin.csv'):
 rows=defaultdict(Counter)
 for r in csv.DictReader(open(path)):
   z=Counter({k:int(v)for k,v in r.items()if k not in ('suite','case')})
   key=(r['suite'],r['horizon'])
   rows[key]+=z
 return rows
def show(rows):
 keys='n old immediate noarm free ctrlfree share near broad unread checked clean noctrl single dormant flat'.split()
 print('suite H',*keys,'pct_unread pct_clean')
 for k,v in rows.items():
    print(*k,*[v[x]for x in keys],round(100*v['unread']/v['n'],2),round(100*v['clean']/v['n'],2))
if __name__=='__main__':
 show(totals())
 print('top cases among h16')
 for r in sorted(csv.DictReader(open('rejoin_sites.csv')),key=lambda r:-int(r['clean']))[:8]:print(*r.values())
