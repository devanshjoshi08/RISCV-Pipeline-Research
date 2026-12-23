import csv,sys
from collections import defaultdict
from statistics import mean
from math import sqrt
by=defaultdict(list)
for source in sys.argv[1:]:
    for r in csv.DictReader(open(source)):
        by[tuple(int(r[k]) for k in ('masked','age','B'))].append({k:float(v) for k,v in r.items()})
fields=['confidence','dense','race','fixed_latent','ordered','sparse','both','p_rows','q_rows','race_rows']
fields=[k for k in fields if k in next(iter(by.values()))[0]]
print('m age B n', *fields,'gain_race','se_race',*(('gain_ordered','se_ordered') if 'ordered' in fields else ('gain_fixed','se_fixed')))
for key,rows in sorted(by.items()):
    avg=lambda k:mean(r[k] for r in rows)
    se=lambda k:sqrt(sum(r[k]**2 for r in rows))/len(rows)
    vals=[avg(f) for f in fields]+[avg('sparse')-avg('race'),se('delta_se')]
    if 'ordered' in fields:vals+=[avg('sparse')-avg('ordered'),se('paired_se')]
    if 'fixed_latent'in fields:vals+=[avg('sparse')-avg('fixed_latent'),se('paired_se')]
    print(*key,len(rows),*['%.5f'%x for x in vals])
