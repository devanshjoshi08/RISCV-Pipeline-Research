import csv,sys,statistics as st,random
from collections import defaultdict
for f in sys.argv[1:]:
    rows=list(csv.DictReader(open(f)));by=defaultdict(dict)
    for r in rows:by[int(r['T']),r['mode'],int(r['b'])][int(r['lane'])]=r
    print(f)
    print('T mode b lanes mean_ms median_ms median_ratio geom_speed lo hi faster calls rows misses syncs uniq4 wrong_tokens wrong_pos wrong_conf')
    for key,d in sorted(by.items()):
        base=by[key[0],'dense',32]
        assert d.keys()==base.keys()
        ls=lambda field:[float(r[field])for r in d.values()]
        ratios=[float(base[l]['ms'])/float(r['ms'])for l,r in d.items()]
        rng=random.Random(77804)
        values=sorted(st.geometric_mean(rng.choices(ratios,k=len(ratios)))for _ in range(3000))
        print(*key,len(ratios),*['%.4f'%a for a in (st.mean(ls('ms')),st.median(ls('ms')),st.median(ratios),st.geometric_mean(ratios),values[74],values[2924])],sum(r>1 for r in ratios),*['%.3f'%st.mean(ls(f))for f in ('calls','rows','misses','syncs','distinct4')],*[int(sum(ls(f)))for f in ('wrong','pos_wrong','conf_wrong')])
