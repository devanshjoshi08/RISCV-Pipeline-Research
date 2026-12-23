"""Run an independently implemented six-bank predictor. Check every supplied score."""
from pathlib import Path
import csv,os,sys,hashlib,subprocess,argparse
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
root=D.parent
def load(p):
    with open(p)as f:return list(csv.DictReader(f))
def panel(ds):
    if ds=='pip':
        for r in load(root/'audit/stream_hashes.csv'):
            name=r['trace'];p=root/'audit/pip_streams'/f'pip.{name}.policy2.bin'
            yield name,p,400000,r['sha256']
    else:
        for r in load(root/'frontend'/(ds+'_census.csv')):
            name=r['name'];p=root/'scratch/edges'/ds/(name+'.edge')
            yield name,p,int(r['instructions'])//3,r['edge_sha256']
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--jobs',type=int,default=1)
    a.add_argument('--panels',nargs='+',default=['pip','spec26','server','gtrace_v2'])
    a.add_argument('--second',action='store_true')
    args=a.parse_args()
    if args.second:os.environ['MORE_CONTROLS']='1'
    else:os.environ.pop('MORE_CONTROLS',None)
    exe=root/'scratch/bin/six';exe.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',D/'six.cc','-o',exe],check=True)
    checks=0
    for ds in args.panels:
        prior='guard.csv'if ds=='pip'else'guard-X-'+ds+'.csv'
        ref={(r['trace'],r['seed'],r['model']):r for r in load(root/'branches'/prior)if r['gen']=='path'}
        original={(r['trace'],r['seed'],r['policy']):r for r in load(D/(ds+'.csv'))if r['variant']=='7'} if args.second else {}
        def job(inp):
            name,p,want,h=inp
            assert hashlib.sha256(p.read_bytes()).hexdigest()==h
            output=subprocess.check_output([exe,p,ds,name,str(want),ds],text=True)
            matched=0
            for line in output.strip().splitlines():
                _,n,v,seed,policy,*cols=line.split(',')
                if args.second:
                    if v=='7' and (n,seed,policy)in original:
                        row=original[n,seed,policy]
                        assert ','.join(row.values())==line,(line,row)
                        if policy in ['base','all32']:matched+=1
                    continue
                if int(v):continue
                row=ref[n,seed,policy];keys='total prior miss drift alloc write blocked overridden'.split()
                assert cols[:len(keys)]==[row[k]for k in keys],(line,row)
                matched+=1
            assert matched==(10 if ds=='pip'and not args.second else 4)
            return name,output,matched
        out=D/(ds+('_second' if args.second else '')+'.csv')
        with out.open('w')as f, ThreadPoolExecutor(args.jobs)as pool:
            print('panel,trace,variant,seed,policy,total,base,errors,changed,candidates,alloc,denied,switched,stale,weakselector,alias,'+','.join('b'+str(i)for i in range(6)),file=f)
            for name,output,matched in pool.map(job,panel(ds)):
                print(output,end='',file=f,flush=True);checks+=matched
                print(ds,name,'matched',checks,flush=True)
if __name__=='__main__':main()
