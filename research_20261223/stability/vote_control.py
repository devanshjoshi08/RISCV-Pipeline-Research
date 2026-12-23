"""Allocate equal nominal capacity to three smaller independent seeds."""
from run import getcases,cmd
from build import root,D,S,build
import csv,statistics,os,subprocess,argparse
from concurrent.futures import ThreadPoolExecutor
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--jobs',type=int,default=1)
    args=a.parse_args()
    base={r['trace']:r for r in csv.DictReader((D/'pilot_votes.csv').open())if r['rng']=='0'}
    exe=build(small=True)
    wd=exe.parent
    diff=wd/'diff';subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',D/'diff.cc','-o',diff],check=True)
    with (D/'compact.csv').open('w')as f,ThreadPoolExecutor(args.jobs)as pool:
        print('trace,n,full_avg9,full_vote3,full_vote9,'+','.join('small'+str(i)for i in range(9))+',vote012,vote345,vote678,small_vote9',file=f)
        for name,p,skip in getcases():
            if name not in base:continue
            ref=base[name]
            path=wd/(name+'.in')
            subprocess.run([exe,'convert',p,path],check=True)
            def one(seed):
                v=wd/f'{name}.{seed}.bin'
                n,m,_=map(int,cmd(exe,'run',path,v,64,0,seed,skip,0,skip).split(','))
                assert n==int(ref['n'])
                return v,m
            files,small=zip(*pool.map(one,range(9)))
            scores=[list(map(int,cmd(diff,'votes',*files[j:],*files[:j]).split(',')))for j in [0,3,6]]
            assert tuple(scores[0][7:16])==small and len(set(z[4]for z in scores))==1
            refmean=statistics.mean(int(ref['seed'+str(i)])for i in range(9))
            print(name,ref['n'],refmean,ref['vote3'],ref['vote9'],*small,*[z[1]for z in scores],scores[0][4],sep=',',file=f,flush=True)
            for x in files:x.unlink()
            path.unlink()
    rows=list(csv.DictReader((D/'compact.csv').open()))
    for f in ['full_avg9','full_vote3','full_vote9','small0','vote012','vote345','vote678','small_vote9']:
        print(f,sum(float(r[f])for r in rows))
    print('triple wins vs mean full',sum(statistics.mean(int(r[f])for f in ['vote012','vote345','vote678']) < float(r['full_avg9'])for r in rows),'/',len(rows))
if __name__=='__main__':main()
