from pathlib import Path
import csv,collections,statistics as st,sys
D=Path(__file__).resolve().parent
p=collections.defaultdict(dict)
for tag in sys.argv[1:]or['panel','sensitivity']:
    for r in csv.DictReader((D/(tag+'.csv')).open()):
        def col(*keys):return tuple(int(r[k])for k in keys)
        k=col('slots','rob','l1','lat','pf','lead')
        assert (r['name'],int(r['mode']))not in p[k]
        p[k][r['name'],int(r['mode'])]=r
def ratio(y,x):return 100*(1-y/x)
for key,values in p.items():
    names=sorted(set(k[0]for k in values))
    assert len(names)==3
    kinds=sorted(set(k[1]for k in values))
    assert 0 in kinds and 3 in kinds
    def cycles(n,k):return int(values[n,k]['cycles'])
    comp=lambda k:st.geometric_mean(cycles(n,k)/cycles(n,0)for n in names)
    print(*key,'base',sum(cycles(n,0)for n in names),'cut%',*[str(k)+'='+str(round(100*(1-comp(k)),3))for k in kinds if k],'panel',*[round(ratio(cycles(n,3),cycles(n,0)),3)for n in names],'traffic',*(sum(int(values[n,0][k])for n in names)for k in ['reads','sent','consumed','late']),'lat',round(sum(int(values[n,0]['timing'])for n in names)/sum(int(values[n,0][k])for n in names for k in ['l1hit','l2hit','l3hit','dram']),3))
