"""Compare short-circuit paths on identical decisions and explicit prefetch alternatives."""
from generate import D,R,S,sha,subprocess,csv,os
import sys
def main():
    tag='sensitivity'if 'sensitivity'in sys.argv else 'panel'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Wall','-Wextra',D/'sim.cc','-o',S/'sim'],check=True)
    tests=[(0,0),(1,1),(2,4),(3,4),(3,12),(3,32)]
    params=[(20,384,32,170)]
    if tag=='sensitivity':
        tests=[(0,0),(1,1),(3,4),(3,12)]
        params=[(12,192,32,120),(32,512,64,220)]
    with (D/(tag+'.csv')).open('w')as out:
        print('name,pf,lead,mode,slots,rob,l1,lat,cycles,loads,stores,wrong,site,issued,early,shortcut,l1hit,l2hit,l3hit,dram,timing,ldmiss,merged,reads,trigger,sent,drop,consumed,late,blocked,queue,occupancy',file=out,flush=True)
        for row in csv.DictReader((D/'input.csv').open()):
            f=S/(row['name']+'.bin');assert sha(f)==row['event_sha']
            for config in params:
                for pf,lead in tests:
                    modes='0123'if tag=='panel' else '03'
                    v=subprocess.check_output([S/'sim',f,str(pf),str(lead),modes,*map(str,config)],text=True)
                    for m,r in zip(modes,v.splitlines(),strict=True):
                        x=r.split(',')
                        assert len(x)==31 and x[2]==m and x[10:12]==[row['errors'],row['site_errors']]
                        assert int(x[13])<=int(row['data'])and int(x[13])<=int(x[12])
                        print(row['name'],r,sep=',',file=out,flush=True)
                    print(row['name'],pf,lead,config,[s.split(',')[7]for s in v.splitlines()],flush=True)
if __name__=='__main__':main()
