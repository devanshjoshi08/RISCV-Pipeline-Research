"""Re-run only cases with generator-dependent first eligibility, at a common event."""
from run import getcases,cmd
from build import D,S,root,build
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,csv,os,subprocess
def go():
    exe=build(instrument=True,single=True);d=exe.parent;dif=d/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',D/'diff.cc','-o',dif],check=True)
    prev={}
    for r in csv.DictReader((D/'one_0.csv').open()):prev.setdefault(r['trace'],set()).add(int(r['fired']))
    with (D/'common.csv').open('w')as out, ThreadPoolExecutor(2)as pool:
        print('trace,mode,iter,trigger,fired,missing,n,base,alter,diff,provider_diff,sum_diff,tage_diff,random_diff,high_diff,first,last,random_first,direct,'+','.join(f'd{i},n{i}'for i in range(6)),file=out)
        for name,raw,skip in getcases():
            if len(prev.get(name,()))<2:continue
            path=d/(name+'.common');tape=d/(name+'.common.choices')
            pos=max(prev[name]);subprocess.run([exe,'convert',raw,path],check=True)
            def trial(code):
                m,k=code;p=d/(name+'.common.'+str(m)+'.'+str(k))
                env=dict(os.environ,STABILITY_TAPE=str(tape))
                log=subprocess.check_output(list(map(str,[exe,'run',path,p,64,m,0,pos,k,skip])),env=env,text=True).strip().splitlines()[-1]
                count,errors,fired,calls,used,changed,missing,wrote=map(int,log.split(','))
                return p,fired,missing
            base=dict(zip([0,4,5,8],pool.map(trial,[(2,0),(4,0),(5,0),(8,0)])));base[3]=base[0]
            modes=[0,3,4,5,8];count=0
            while True:
                count+=1
                tests=dict(zip(modes,pool.map(trial,[(m,5)for m in modes])))
                fired={r[1]for r in tests.values()}
                print(name,pos,fired,flush=True)
                if len(fired)==1 or 0 in fired:break
                assert pos<max(fired)and count<20
                pos=max(fired)
            for m,(p,trigger,missing)in tests.items():
                if trigger:
                    values=cmd(dif,'pair',base[m][0],p,trigger)
                    print(name,m,count,pos,trigger,missing,values,sep=',',file=out,flush=True)
            for q in {path,tape,*[v[0]for v in base.values()],*[v[0]for v in tests.values()]}:q.unlink()
if __name__=='__main__':go()
