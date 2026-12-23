#!/usr/bin/env python3
import sys,csv,collections
def scores(fn):
    rows=list(csv.DictReader(open(fn)))
    d=collections.defaultdict(collections.Counter)
    for r in rows:
        d[(r['mode'],int(r['cutoff']))].update({k:int(v) for k,v in r.items() if v.isdecimal()})
    print(fn, len(rows)//28,"programs")
    print("mode run coverage% wrong% missPKI new_correctPKI new_wrongPKI new_downstreamPKI new_miss1PKI uniquePKI freshPKI")
    for k,s in sorted(d.items()):
        n=s['roi']/1000
        print(*k,round(s['proposed']*100/s['eligible'],3),round(s['miss']*100/max(s['proposed'],1),3),*[round(s[x]/n,4) for x in ('miss','additional','additional_bad','add_critical','add_miss1','unique','fresh')])
if __name__=='__main__':
    for f in sys.argv[1:]:scores(f)
