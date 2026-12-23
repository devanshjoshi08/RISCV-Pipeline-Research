from collections import Counter,defaultdict
import csv,sys
def run(src='traffic.csv'):
 records=list(csv.DictReader(open(src)))
 agg=defaultdict(Counter)
 keys='Q lag W burst delay recovery hidden consume cache group'.split()
 for r in records:
    r.pop('case')
    k=tuple(int(r.pop(x)) for x in keys)
    agg[k].update({k:int(v) for k,v in r.items()})
 print(src,'Q lag W burst del rec hid con cache grp  cycles xtra %  fstall ffull tstall repair hit%%   conf  predRead trainRead repairRead')
 for k,v in agg.items():
    q,lag,w,burst,delay,recovery,hidden,consume,cache,group=k
    ref=agg[q,lag,w,burst,0,0,hidden,1,0,8]
    gap=v['cycles']-ref['cycles']
    print(*k,v['cycles'],gap,f"{100*gap/ref['cycles']:.3f}",v['stall'],v['full'],v['trainstall'],v['repairwait'],f"{100*v['hit']/v['misses']:.2f}",v['conflict'],v['predictread'],v['trainread'],v['repairread'])
if __name__=='__main__':
 for src in sys.argv[1:] or ['traffic.csv']:run(src)
