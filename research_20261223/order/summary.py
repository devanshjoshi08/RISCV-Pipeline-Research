import csv,sys,random,statistics as s
from collections import defaultdict
group=defaultdict(lambda:defaultdict(dict))
for r in csv.DictReader(open(sys.argv[1])):
    key=r['method']+'-'+r['dispatch']
    tab=group[int(r['n'])][key]
    assert r['lane']not in tab
    tab[r['lane']]=[float(r['ms']),int(r['passes'])]
for n,rows in group.items():
    ref=rows['joined-8']
    print('n method lanes mean_ms median_ms calls relative_to_joined CIlo CIhi wins')
    for key,v in sorted(rows.items()):
        assert set(ref)==set(v)
        ratio=[v[i][0]/ref[i][0]for i in ref]
        rng=random.Random(357)
        boot=sorted(s.geometric_mean(rng.choices(ratio,k=len(ratio)))for _ in range(3000))
        t,k=list(zip(*v.values()))
        print(n,key,len(v),*[round(i,3)for i in (s.mean(t),s.median(t),s.mean(k),s.geometric_mean(ratio),boot[74],boot[2924])],sum(i>1 for i in ratio))
