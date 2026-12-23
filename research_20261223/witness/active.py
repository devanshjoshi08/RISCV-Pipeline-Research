from build_ledger import D,W,root,prepare
from record import read,digest,inputs
from run import cmd
from concurrent.futures import ThreadPoolExecutor
import argparse,csv,os,subprocess
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--extra',action='store_true')
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--policy',nargs='+',type=int,default=[1,2,4,5,8,9,14,15])
    p.add_argument('--modes',nargs='+',type=int,default=[0,4])
    p.add_argument('--seed',type=int,default=0)
    p.add_argument('--label',default='first')
    a=p.parse_args()
    exe=prepare(True);sub=exe.parent
    diff=sub/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',root/'stability/diff.cc','-o',diff],check=True)
    panel='extra' if a.extra else 'pilot'
    with (D/f'{panel}_{a.label}_{a.seed}.csv').open('w')as f, ThreadPoolExecutor(a.jobs)as pool:
        print('trace,mode,seed,id,conditions,ref,errors,diff,draws,policy,bits,attempts,probes,denied,affected,n,hits,trained,evicted',file=f,flush=True)
        for name,path,skip,ctl in inputs(a.extra):
            raw=sub/(name+'.input')
            subprocess.run([exe,'convert',path,raw],check=True)
            for mode in a.modes:
                def trial(model):
                    dest=sub/(name+'.'+str(model));log=dest.with_suffix('.'+str(model)+'.log')
                    out=subprocess.check_output(list(map(str,[exe,'run',raw,dest,64,mode,a.seed,skip,0,skip])),text=True,env=dict(os.environ,GATE=str(model),GATE_LOG=str(log)))
                    n,errors,_,calls,*_=map(int,out.strip().splitlines()[-1].split(','))
                    stats=log.read_text().strip()
                    log.unlink()
                    assert n==int(ctl['conditions'])
                    if not mode and not a.seed and not model:assert digest(dest)==ctl['response_sha']and calls==int(ctl['draws'])
                    return model,dest,n,errors,calls,stats
                results=list(pool.map(trial,[0]+a.policy))
                base=results[0]
                for model,dest,n,errors,calls,stats in results:
                    counts=cmd(diff,'pair',base[1],dest,skip).split(',')
                    assert int(counts[0])==n and int(counts[1])==base[3] and int(counts[2])==errors
                    print(name,mode,a.seed,model,n,base[3],errors,counts[3],calls,stats,sep=',',file=f,flush=True)
                for r in results:r[1].unlink()
                print(name,mode,flush=True)
            raw.unlink()
if __name__=='__main__':run()
