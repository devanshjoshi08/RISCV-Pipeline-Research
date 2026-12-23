from pathlib import Path
import csv
rows=list(csv.DictReader((Path(__file__).parent/'counts.csv').open()))
for suite in ('server','gtrace_v2','spec26'):
    for w in ('32','64'):
        part=[r for r in rows if r['suite']==suite and r['width']==w]
        z={k:sum(int(r[k]) for r in part) for k in list(part[0])[2:]}
        print(suite,w,*[z[k] for k in 'roi packets rets tail stack4 extra4 gen4 gen8 paired'.split()],round(1e3*z['paired']/z['roi'],3))
        assert z['paired']<=z['good']<=z['forecast']
        assert z['extra4']<=z['stack4']<=z['tail']<=z['match']<=z['rets']
