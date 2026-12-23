import csv
from pathlib import Path
raw=list(csv.DictReader((Path(__file__).resolve().parent/'census.csv').open()))
fields='slow partial noOlder alias behind twoYounger firstPrior apAll apPrefix apPred apShort ap1 k3 k4 k8'.split()
print('case',*fields)
for tail in ['0','24']:
    rows=[r for r in raw if r['pc']=='0x0' and r['tail']==tail]
    for name,panel in [('CBP',[r for r in rows if '_' in r['trace'] and not r['trace'][0].isdigit()]),('SPEC',[r for r in rows if r['trace'][0].isdigit()])]:
        print(name+tail,*[sum(int(r[k])for r in panel)for k in fields])
    for r in sorted(rows,key=lambda x:-int(x['slow']))[:5]:
        print(r['trace'][:20],*[r[k]for k in fields])
