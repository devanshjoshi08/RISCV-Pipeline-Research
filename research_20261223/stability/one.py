"""Move exactly one update across one conditional history callback. No branch inversion."""
from run import getcases,cmd
from build import D,S,root,build
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,csv,os,hashlib,subprocess
def run():
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--jobs',type=int,default=2)
    q.add_argument('--seed',type=int,default=0)
    a=q.parse_args()
    exe=build(instrument=True,single=True);d=exe.parent;dif=d/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',D/'diff.cc','-o',dif],check=True)
    with (D/f'one_{a.seed}.csv').open('w')as out,(D/f'draw_{a.seed}.csv').open('w')as draw, ThreadPoolExecutor(a.jobs)as pool:
        print('trace,mode,requested,fired,calls,changed,missing,n,base,alter,diff,provider_diff,sum_diff,tage_diff,random_diff,high_diff,first,last,random_first,direct,'+','.join(f'd{i},n{i}'for i in range(6)),file=out)
        print('trace,fired,first_draw_time0,first_draw_time1,stream_index,event,phase,site,prior_seed,phist0,phist1,pt0,pt1,next_seed0,next_seed1,same_key,same_seed,changed_history,changed_value',file=draw)
        for name,p,skip in getcases():
            path=d/(name+'.in');tape=d/(name+'.choices')
            pos=skip+100000
            subprocess.run([exe,'convert',p,path],check=True)
            def job(data):
                m,k=data;file=d/f'{name}.{m}.{k}'
                env=dict(os.environ,STABILITY_TAPE=str(tape))
                if (m,k)in [(2,0),(0,5)]:env['DRAW_LOG']=str(d/f'{name}.{k}.log')
                row=subprocess.check_output(list(map(str,[exe,'run',path,file,64,m,a.seed,pos,k,skip])),env=env,text=True).strip().splitlines()[-1]
                n,errors,fired,calls,used,changed,missing,wrote=map(int,row.split(','))
                return file,fired,calls,changed,missing
            base=job((2,0))
            tests=[(m,k) for m in [0,3,4,5,8] for k in ([5]if m in [0,3]else[0,5])]
            material=dict(zip(tests,pool.map(job,tests)))
            when=material[0,5][1]
            for (m,k),(file,fired,calls,changed,missing)in material.items():
                if not k:continue
                baseline=base[0]if m in [0,3]else material[m,0][0]
                if not fired:continue
                if m==3:assert fired==when
                delta=cmd(dif,'pair',baseline,file,fired)
                print(name,m,pos,fired,calls,changed,missing,delta,sep=',',file=out,flush=True)
            logs=[d/f'{name}.{k}.log'for k in (0,5)]
            baseline,test=[list(csv.reader(p.open()))for p in logs]
            # A timing displacement can affect when a call is made while leaving
            # its value unchanged. Identify *value* divergence by ordinal, checking
            # that the same architectural event remains at that ordinal.
            for x,y in zip(baseline,test):
                if x[-1]==y[-1]:continue
                row=[name,when,x[0],y[0],*x[1:6],x[6],y[6],x[7],y[7],x[8],y[8],int(x[1:5]==y[1:5]),int(x[5]==y[5]),int(x[6:8]!=y[6:8]),int((int(x[-1])^int(y[-1]))&127!=0)]
                print(*row,sep=',',file=draw,flush=True);break
            for file in [path,tape,*logs,base[0],*[v[0]for v in material.values()]]:file.unlink()
            print(name,when,flush=True)
if __name__=='__main__':run()
