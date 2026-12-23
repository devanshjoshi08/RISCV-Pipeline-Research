from pathlib import Path
import collections,csv,sys
def summarize(p,details=False):
    ds=collections.defaultdict(collections.Counter); per=collections.defaultdict(collections.Counter)
    for row in csv.DictReader(open(p)):
        n,m,g=map(row.pop,['name','mode','guard'])
        key=m,int(g)
        c=collections.Counter({k:int(v) for k,v in row.items()})
        c['net']=c['wins']-c['losses']
        ds[key].update(c);per[key][n]=c['net']
    if not ds:return
    print(p,len(per['cross',0]),ds['cross',0]['miss'])
    for k,c in sorted(ds.items()):
        if not details and k[1] not in (0,32): continue
        print('%7s %3d %3d+%3d- saved %6d/%6d = %6d (%6.2f%%)'%(k[0],k[1],sum(x>0 for x in per[k].values()),sum(x<0 for x in per[k].values()),c['wins'],c['losses'],c['net'],100*c['net']/max(c['miss'],1)),per[k].most_common(3))
    return ds,per
if __name__=='__main__':
 for p in sys.argv[1:]: summarize(p)
