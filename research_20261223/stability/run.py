from build import D,S,root,build
import subprocess,sys,csv,os,argparse,hashlib,concurrent.futures
def getcases():
    inp=root/'inputs'
    for r in csv.DictReader((inp/'cbp_windows.csv').open()):
        if r['member']=='0' and r['window']=='0':
            p=root/'scratch/traces/cbp'/r['path']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==r['gzip_sha256']
            yield p.stem,p,800000
    for ds in ['spec26','server','gtrace_v2']:
        for r in csv.DictReader((root/'frontend'/(ds+'_census.csv')).open()):
            p=root/'scratch/edges'/ds/(r['name']+'.edge')
            assert hashlib.sha256(p.read_bytes()).hexdigest()==r['edge_sha256']
            yield ds+'_'+p.stem,p,500000
def cmd(*xs):
    return subprocess.check_output(list(map(str,xs)),text=True).strip().splitlines()[-1]
def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--extra',action='store_true')
    arg.add_argument('--only',nargs='*')
    arg.add_argument('--jobs',type=int,default=2)
    a=arg.parse_args()
    replay=build();compare=S/'diff'
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20',D/'diff.cc','-o',compare],check=True)
    keep={'compress_0_0','int_0_0','web_0_0','fp_0_0','infra_0_0','media_0_0','server_renaissance-finagle-chirper','spec26_723.llvm_r.sp1','gtrace_v2_charlie'}
    tp='extra' if a.extra else 'pilot'
    stock={r['case']:int(r['miss'])for r in csv.DictReader((root/'rank/cbp00.csv').open())}
    with (D/(tp+'_pair.csv')).open('w') as pairs,(D/(tp+'_votes.csv')).open('w') as votes,concurrent.futures.ThreadPoolExecutor(a.jobs)as pool:
        print('trace,rng,kind,requested,fired,n,base,alter,diff,provider_diff,sum_diff,tage_diff,random_diff,high_diff,first,last,random_first,direct,'+','.join(f'd{i},n{i}'for i in range(6)),file=pairs)
        print('trace,rng,n,vote3,vote5,vote7,vote9,weighted9,high_split,'+','.join([f'seed{i}' for i in range(9)]+[f'err{i}'for i in range(10)]),file=votes)
        for name,p,skip in getcases():
            if a.only and name not in a.only:continue
            if not a.only and (name in keep)==a.extra:continue
            path=S/(name+'.in')
            subprocess.run([replay,'convert',p,path],check=True)
            for rnd in [0,1]:
                def test(t):
                    seed,kind,pos=t
                    v=S/f'{name}.{rnd}.{seed}.{kind}.{pos}.bin'
                    log=cmd(replay,'run',path,v,64,rnd,seed,pos,kind,skip)
                    n,errors,fired=map(int,log.split(','))
                    if not rnd and not seed and not kind and name in stock:assert errors==stock[name],(name,errors)
                    return v,fired
                todo=[(j,0,skip)for j in range(9)]+[(0,k,skip+q)for k in [(1 if not rnd else 3),2,4] for q in [100000,325000,550000]]
                results=list(pool.map(test,todo))
                items=[z[0] for z in results]
                print(name,rnd,cmd(compare,'votes',*items[:9]),sep=',',file=votes,flush=True)
                for (seed,kind,pos),(v,fired)in zip(todo[9:],results[9:]):
                    print(name,rnd,kind,pos,fired,cmd(compare,'pair',items[0],v,fired),sep=',',file=pairs,flush=True)
                for v in items:v.unlink()
            path.unlink()
            print(name,flush=True)
if __name__=='__main__':main()
