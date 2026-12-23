from build import V,W,root,sha,cfg
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,json,hashlib,csv,re,argparse
T=root/'scratch/timed'
def assess(t):
    case,pre,post,mode=t
    env=dict(os.environ,PRE=str(pre),POST=str(post),STEER='0',TAPE_A=str(T/'native'/(case+'_20_0.bp')),TAPE_B=str(T/'native'/(case+'_20_9.bp')))
    for key in ['PAIR_PRF','PAIR_EARLY','UBSAN_OPTIONS']:env.pop(key,None)
    path=W/'check';path.mkdir(exist_ok=True)
    def f(ext):return path/(f'{case}_{pre}{post}_{mode}.'+ext)
    env['METRICS']=str(f('met'));env['PAIR_LOG']=str(f('hit'))
    exe=W/mode/'warm'
    cmd=[exe,'--hide-heartbeat','-w','500000','-i','1000000','--json',f('json'),T/(case+'.trace')]
    with f('log').open('w')as log:subprocess.run(cmd,cwd=path,env=env,stdout=log,stderr=log,check=True)
    log=f('log').read_text()
    assert 'Simulation complete CPU 0'in log
    allshifts=re.findall(r'berti.cc:(\d+):\d+: runtime error: shift exponent (-?\d+)',log)
    assert log.count('runtime error:')==len(allshifts),log[:1300]
    if mode!='stock_diag':assert len(allshifts)==0
    roi=json.loads(f('json').read_text())[0]['roi'];c=roi['cores'][0]
    met=f('met').read_text().strip().split(',')
    digest=hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()
    row=[case,pre,post,mode,c['cycles'],c['instructions'],sum(c['mispredict'].values()),met[4],met[12],met[13],';'.join(i+'@'+v for i,v in allshifts),sha(exe),sha(f('hit')),digest]
    print(*row[:8],row[10],row[-1][:10],flush=True)
    return row
def main():
    p=argparse.ArgumentParser();p.add_argument('--tag',default='shift')
    p.add_argument('--cases',nargs='+',default=['tango']);p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--modes',nargs='+',default=['stock_diag','checked'])
    p.add_argument('--pair',nargs='+',default=['01','11'])
    a=p.parse_args()
    with (V/(a.tag+'.csv')).open('w')as f,ThreadPoolExecutor(a.jobs)as pool:
        print('case,pre,post,mode,cycles,instructions,errors,warm_cycles,warm_hash,directions,diagnostic,exe_sha,events_sha,roi_sha',file=f,flush=True)
        for case in a.cases:
            tasks=[(case,int(k[0]),int(k[1]),m)for m in a.modes for k in a.pair]
            for r in pool.map(assess,tasks):print(*r,sep=',',file=f,flush=True)
if __name__=='__main__':main()
