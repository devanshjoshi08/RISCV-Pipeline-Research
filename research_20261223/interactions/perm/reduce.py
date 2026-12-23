import csv,sys,glob
from statistics import mean
keys='m confmean uniform_overlap joint pos_max pos_race race rows reject1 bucket2 rows2 bucket4 rows4 bucket8 rows8'.split()
print('case age',*keys)
for f in sorted(glob.glob('v[0-9].csv')):
    rows=list(csv.DictReader(open(f)))
    for age in (1,4):
        r=[e for e in rows if int(e['age'])==age];u=r[0]
        print(f.replace('.csv','')+'-'+u['T']+'-'+u['scheme'],age,*['%.4f'%mean(float(e[k]) for e in r) for k in keys])
