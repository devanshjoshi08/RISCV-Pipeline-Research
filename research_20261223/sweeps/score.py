from pathlib import Path
import csv,sys,math
from statistics import mean,stdev
from collections import defaultdict
def score(src):
    data=defaultdict(dict);common=set()
    for path in src:
        with Path(path).open() as f:
            for r in csv.DictReader(f):
                a=r.pop('policy');row={k:int(v)for k,v in r.items()}
                key=row['seed'],row['lane']
                assert key not in data[a]
                data[a][key]=row
                common.add(tuple(row[k]for k in ['width','horizon','top']))
    assert len(common)==1
    print('width horizon top',*common.pop())
    base=data['block-keep'];assert len(base)
    print('policy n calls meanSE columns edited/repair retained/eligible changed-heads/eligible benefit_of_block SE wins ties losses')
    for name,tab in data.items():
        assert set(tab)==set(base)
        def vec(k):return [v[k]for v in tab.values()]
        def se(x):return stdev(x)/math.sqrt(len(x))
        def share(a,b):return sum(vec(a))/max(1,sum(vec(b)))
        diff=[tab[k]['passes']-base[k]['passes']for k in base]
        assert all(v['passes']<=v['horizon'] and v['columns']==v['horizon']+v['suffix'] for v in tab.values())
        print(name,len(tab),*[round(x,3)for x in [mean(vec('passes')),se(vec('passes')),mean(vec('columns')),share('fix_changes','corrected'),1-share('revised','suffix'),share('changes','suffix'),mean(diff),se(diff)]],
              *[sum(x>0 for x in diff),diff.count(0),sum(x<0 for x in diff)])
if __name__=='__main__':score(sys.argv[1:])
