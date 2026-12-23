"""A missed allocation with and without advancing random state by the usual two draws."""
from run import getcases,cmd
from build import build,D,S
from concurrent.futures import ThreadPoolExecutor
import subprocess,os,csv,sys,argparse
def main():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--seeds',type=int,default=5)
    q.add_argument('--jobs',type=int,default=2)
    q.add_argument('--transfer',action='store_true')
    a=q.parse_args()
    exe=build(instrument=True,intervene=True)
    work=exe.parent
    dif=work/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',D/'diff.cc','-o',dif],check=True)
    pilot={v['trace']for v in csv.DictReader((D/'pilot_votes.csv').open())}
    tag='transfer' if a.transfer else 'pilot'
    with (D/(tag+'_actions.csv')).open('w')as f, ThreadPoolExecutor(a.jobs)as pool:
        print('trace,mode,seed,kind,n,base,alter,delta,base_eligible,eligible,first,suppressed,calls,diff,bank_diff,sum_diff,first_diff,last_diff',file=f)
        for name,raw,skip in getcases():
            if (name in pilot)==a.transfer:continue
            path=work/(name+'.input')
            subprocess.run([exe,'convert',raw,path],check=True)
            trigger=skip+100000
            for seed in range(a.seeds):
                for mode in [0,8,4]:
                    def trial(kind):
                        output=work/(name+'.'+str(kind)+'.out')
                        v=cmd(exe,'run',path,output,64,mode,seed,trigger,kind,skip)
                        count,errors,_,calls,used,changed,missing,wrote,first,eligible,supp=map(int,v.split(','))
                        return output,count,errors,calls,first,eligible,supp
                    data=list(pool.map(trial,[0,1,2,3,4,5,6]))
                    base=data[0]
                    for kind,trialdata in enumerate(data[1:],1):
                        path1,n,m,calls,first,eligible,supp=trialdata
                        if kind<=4 or kind==6:assert first==data[kind-1 if not kind%2 else 1][4]
                        if mode==4 and kind%2==0:
                            prev=data[kind-1]
                            assert (prev[2],prev[5],prev[6])==(m,eligible,supp)
                            # The ignored native RNG marker can differ. No predictions, scores or
                            # provider decisions can depend on whether we drew and discarded.
                            check=list(map(int,cmd(dif,'pair',prev[0],path1,trigger).split(',')))
                            assert not any(check[3:7])
                        stats=list(map(int,cmd(dif,'pair',base[0],path1,trigger).split(',')))
                        assert stats[1]-stats[2]==base[2]-m
                        print(name,mode,seed,kind,n,base[2],m,base[2]-m,base[5],eligible,first,supp,calls,*stats[3:6],*stats[9:11],sep=',',file=f,flush=True)
                    for trialdata in data:trialdata[0].unlink()
                print(name,seed,flush=True)
            path.unlink()
if __name__=='__main__':main()
