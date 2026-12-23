"""Inspect risk family exclusions from representative witnesses only."""
from onehot import *
labels=('dedup','imm','two','verr')
profs={(r['program'],r['first'],r['later'],r['links']):r['possible']for r in csv.DictReader((W/'profiles.csv').open())}
data=list(csv.DictReader((W/'replay.csv').open()))
def risk(r):
    if not int(r['mask'])&2:return ''
    return profs[r['name'],r['first'],r['later'],r['links']]
print('exclude,events,forced,assignments')
for types in itertools.chain.from_iterable(itertools.combinations(labels,k)for k in range(len(labels)+1)):
    rows=[r for r in data if risk(r)not in types]
    s=solve(rows,True)
    print(' '.join(types),sum(int(r['count'])for r in rows),len(s),output(s),sep=',',flush=True)
