"""Controlled random draw ablations. One correct-path stream per execution."""
from build import D,S,root,build
from run import getcases,cmd
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,csv,hashlib,os,subprocess
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--panel',choices=['pilot','transfer'],default='pilot')
    a.add_argument('--jobs',type=int,default=2)
    a.add_argument('--seed',type=int,default=0)
    a.add_argument('--delay',type=int,default=64)
    r=a.parse_args()
    exe=build(True);vanilla=build()
    out=S/'instrument';diff=out/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',D/'diff.cc','-o',diff],check=True)
    pilot={v['trace'] for v in csv.DictReader((D/'pilot_votes.csv').open())}
    tag=f'{r.panel}_{r.delay}_{r.seed}'
    arms=[0,3,4,5,6,7] if r.panel=='pilot' else [0,3,4,5]
    intervals=[100000,325000,550000] if r.panel=='pilot' else [90000,350000]
    with (D/(tag+'_tape.csv')).open('w')as f,(D/(tag+'_controls.csv')).open('w')as c,ThreadPoolExecutor(r.jobs)as pool:
        print('trace,mode,kind,position,fired,calls,used,changed_draws,missing,n,base,alter,diff,provider_diff,sum_diff,tage_diff,random_diff,high_diff,first,last,random_first,direct,'+','.join(f'd{i},n{i}'for i in range(6)),file=f)
        print('trace,conditions,misses,draws,response_sha,draw_sha,events',file=c)
        for name,raw,skip in getcases():
            if (name in pilot)!=(r.panel=='pilot'):continue
            path=out/(name+'.in');tape=out/(name+'.choices')
            subprocess.run([exe,'convert',raw,path],check=True)
            env=dict(os.environ,STABILITY_TAPE=str(tape))
            def trial(job):
                m,k,pos=job
                v=out/f'{name}.{m}.{k}.{pos}.bin'
                meta=subprocess.check_output(list(map(str,[exe,'run',path,v,r.delay,m,r.seed,pos,k,skip])),text=True,env=env).strip().splitlines()[-1]
                count,err,fired,calls,used,changed,missing,wrote=map(int,meta.split(','))
                return v,(count,err,fired,calls,used,changed,missing,wrote)
            fresh=out/(name+'.original')
            reference=cmd(vanilla,'run',path,fresh,r.delay,0,r.seed,skip,0,skip)
            original,meta=trial((2,0,skip))
            copy,check=trial((3,0,skip))
            assert digest(fresh)==digest(original)==digest(copy)
            assert meta[:4]==check[:4] and meta[-1]==check[4]==check[3] and check[5:]==(0,0,0)
            assert int(reference.split(',')[1])==meta[1]
            print(name,meta[0],meta[1],meta[3],digest(original),digest(tape),tape.stat().st_size//16,sep=',',file=c,flush=True)
            fresh.unlink();copy.unlink()
            baseline={0:original,3:original,6:original,7:original}
            for m in [4,5]:baseline[m]=trial((m,0,skip))[0]
            jobs=[(m,k,skip+p)for k in [2,4]for p in intervals for m in arms]
            for (m,k,pos),(v,results)in zip(jobs,pool.map(trial,jobs)):
                count,err,fired,calls,used,changed,missing,wrote=results
                assert fired>=pos
                use=cmd(diff,'pair',baseline[m],v,fired)
                print(name,m,k,pos,fired,calls,used,changed,missing,use,sep=',',file=f,flush=True)
                v.unlink()
            for x in set(baseline.values()):x.unlink()
            path.unlink();tape.unlink();print(name,flush=True)
if __name__=='__main__':main()
