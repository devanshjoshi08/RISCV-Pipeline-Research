"""Check frozen outputs and selected sensitivity labels. No new data is downloaded."""
import csv,itertools,pathlib,statistics
from summarize import rows,gain
def read(path):
    return list(csv.DictReader(open(path)))
def values(o):
    return {tuple(x[k] for k in ('case','kb','split','policy')):x for x in read(o)}
def compare(a,b):
    x,y=values(a),values(b)
    assert len(x)<=len(y) and all(y[k]==v for k,v in x.items()),(a,b)
    print(a,b,len(x),'match')
def split_table(path):
    rs=rows(path)
    print(path,'case count, miss reduction, active, LRU difference vs unsplit')
    for size in (32,64):
        ref={(x['lru']['case'],x['lru']['split']):x for x in rs if x['lru']['kb']==size}
        for mode in range(5):
            subset=[v for (k,m),v in ref.items() if m==mode]
            stats=[statistics.mean(x) for x in (
                [gain(v) for v in subset],
                [100*v['lru']['dual']/v['lru']['refs'] for v in subset],
                [100*(1-v['lru']['cost']/ref[v['lru']['case'],0]['lru']['cost']) for v in subset])]
            print(size,mode,len(subset),*[round(x,3) for x in stats])
if __name__=='__main__':
    assert len(read('smoke.csv'))==30
    assert len(rows('xnn_grid.csv'))==360 and len(rows('xnn_vector.csv'))==20
    assert all(len(read(f'dpc_replica{i}.csv'))==150 for i in (1,2))
    assert all(sum(int(r[k]) for k in ('ma','mw','mc','ms','mp'))==int(r['read'])+int(r['write'])
       for name in ('xnn_grid.csv','xnn_vector.csv','dot_extra.csv','dot_holdout.csv') for r in read(name))
    compare('dot_base.csv','dot_extra.csv')
    for path in ('dot_alias.csv','xnn_packing.csv'):split_table(path)
