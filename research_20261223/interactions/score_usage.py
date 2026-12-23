#!/usr/bin/env python3
import csv,sys,collections
def stats(path):
    rows=list(csv.DictReader(open(path)))
    out=collections.defaultdict(collections.Counter)
    for r in rows:
        out[r['group']].update({k:int(v) for k,v in r.items() if v.isdecimal()})
    ks='hit wrong equal nonconst samepc sameea nondir sourcewr shortstore stack large lag100 nomem near'.split()
    print(path,'nrel/live',out['all']['nrel'],out['all']['live'])
    print('group',*ks)
    for k,s in sorted(out.items()):
        print(k,*[round(s[m]*1000/s['roi'],4) for m in ks])
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:stats(p)
