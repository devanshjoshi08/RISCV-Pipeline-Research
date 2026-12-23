"""Produce the fixed-error comparison table and assert its controls."""
from pathlib import Path
import sys,csv,collections
here=Path(__file__).resolve().parent
def main():
    path=here/(sys.argv[1] if len(sys.argv)>1 else 'coupled.csv')
    names=collections.defaultdict(dict)
    for row in csv.DictReader(path.open()):
        key=(row['name'],row['profile'],row['config'])
        trial=(int(row['crack']),int(row['mode']))
        assert trial not in names[key]
        names[key][trial]=row
    free={(r['name'],r['profile'],r['config']):r for r in csv.DictReader((here/'timing.csv').open()) if r['mode']=='0'}
    columns=['name','legacy','fixed','misses','legacy_snap_pct','legacy_remap_pct','fixed_snap_pct','fixed_all_pct','single_pct','tail_pct','barrier_pct','paired','dispersed','gap','tails','slow']
    writer=csv.writer(sys.stdout,lineterminator='\n');writer.writerow(columns)
    for group,data in names.items():
        if len(data)!=10:continue
        def get(c,m,col='roi_cycles'):return int(data[c,m][col])
        def diff(a,b):
            return '%.4f'%(100*(get(*a)/get(*b)-1))
        if group in free:
            ref=free[group]
            for k in ref:assert ref[k]==data[0,0][k],(group,k)
        for r in data.values():
            for col in ['pinned_misses','sha256','cond','misses','allcond']:
                assert r[col]==data[0,0][col]
            if r['crack']=='2':assert r['paired']==data[2,0]['paired']
        assert get(0,15,'paired')==get(2,0,'paired')==get(1,7,'paired')
        writer.writerow([group[0],get(0,0),get(2,0),get(0,0,'misses'),diff((0,6),(0,0)),diff((0,8),(0,0)),diff((2,6),(2,0)),diff((2,7),(2,0)),diff((1,7),(2,7)),diff((2,23),(2,7)),diff((2,55),(2,23)),*[get(2,23,k) for k in ['paired','pairlate','pairwait','loadtail','slower_tail']]])
if __name__=='__main__':main()
