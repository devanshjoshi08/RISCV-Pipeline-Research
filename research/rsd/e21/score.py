from pathlib import Path
from collections import defaultdict
import csv,sys
here=Path(__file__).resolve().parent
def read(f):
    with f.open() as d:return list(csv.DictReader(d))
def get():
    n={r['program']:int(r['instructions']) for fn in ['branch_reference','branch_holdout'] for r in read(here.parent/'e12'/(fn+'.csv'))}
    c=defaultdict(dict)
    for pad in (0,4,64,256):
        for r in read(here/f'screen{pad}.csv'):
            key=(r['model'],int(r['delay']),int(r['mode']),int(r['k']),int(r['motif']))
            assert (pad,r['program']) not in c[key]
            c[key][pad,r['program']]=int(r['misses'])
    assert all(len(v)==44 for v in c.values())
    return n,c
if __name__=='__main__':
    n,c=get()
    print('model,delay,mode,k,motif,mean_total,delta_mpki,programs_win,programs_lose')
    for (m,d,t,k,a),v in sorted(c.items()):
        if t==0:
            assert all(v[0,p]==int(r['misses']) for r in read(here.parent/'e20/screen.csv')
                       if r['model']==('tag10' if m=='tage' else m) and int(r['delay'])==d for p in [r['program']])
        b=c[m,d,0,3,0]
        delta={p:sum(v[pad,p]-b[pad,p] for pad in (0,4,64,256))/4 for p in n}
        print(m,d,t,k,a,sum(v.values())/4,round(sum(1000*x/n[p] for p,x in delta.items())/len(n),5),sum(x<0 for x in delta.values()),sum(x>0 for x in delta.values()),sep=',')
