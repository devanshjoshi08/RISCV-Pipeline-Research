from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,csv,hashlib,sys,subprocess,os
D=Path(__file__).resolve().parent
R=D.parent
S=R/'scratch'
exe=S/'visibility/probe'
def rows(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def args():
    q=argparse.ArgumentParser()
    for name,default in [('delay',64),('repair',0),('entries',4096),('rng',4),('seed',0),('packed',1),('jobs',1)]:q.add_argument('--'+name,type=int,default=default)
    q.add_argument('--invalid',action='store_true')
    q.add_argument('--strong',action='store_true')
    q.add_argument('--ext',action='store_true')
    q.add_argument('--subset',default='pilot',choices=['pilot','transfer','all','server','focus','spec26','last'])
    q.add_argument('--tag',default='pilot')
    q.add_argument('--modes',type=int,nargs='+',default=list(range(14)))
    return q.parse_args()
labels='both hits split base alloc provider split_alloc all flag flag_split plain hit_provider raw hit_raw pc_hidden pc_both pc_hits pc_sample pc_sat pc_select late_all late_split late_tag hit_gate split_gate late_full_gate base_hidden pc_weak'.split()
def simulate(a):
    assert not a.strong or 'strong'in a.tag
    assert not a.invalid or 'invalid'in a.tag
    k={(r['suite'],r['case']):r for r in rows(R/'branches/hidden-summary-X.csv')}
    tool=exe.parent/'ext/probe' if a.ext else exe
    assert a.ext or getattr(a,'short',False) or max(a.modes)<14
    exe_sha=sha(tool)
    env=dict(os.environ)
    for enabled,var in ((a.strong,'STRONG_NT'),(a.invalid,'INIT_INVALID')):
        env.pop(var,None)
        if enabled:
            assert a.ext
            env[var]='1'
    
    with (D/(a.tag+'.csv')).open('w') as out,ThreadPoolExecutor(a.jobs)as pool:
        print('suite,case,roi,mode,delay,packed,repair,entries,rng,seed,n,hits,hidden,target,miss,nt_miss,tage,no_tag,train,miss_train,base_train,alloc_req,bypass,firstnt,hist,flags,pred,edge_sha,exe_sha',file=out)
        for ds in (['gtrace_last']if a.subset=='last'else ['gtrace_v2','server','spec26']):
            for r in rows(R/'frontend'/(ds+'_census.csv')):
                name=r['name'];ref=k[ds,name] if ds!='gtrace_last' else None
                if a.subset=='pilot'and ref['pilot']!='1':continue
                if a.subset=='transfer'and ref['pilot']!='0':continue
                if a.subset=='server'and ds=='spec26':continue
                if a.subset=='spec26'and ds!='spec26':continue
                if a.subset=='focus'and name not in ('dacapo-spring','benchbase-tpcc','bravo','merced','tango'):continue
                edge=S/'edges'/ds/(name+'.edge')
                assert sha(edge)==r['edge_sha256']
                n=int(r['instructions'])
                assert not ref or n-n//3==int(ref['roi'])
                def work(m):
                    p=list(map(str,[m,a.delay,a.packed,a.repair,a.entries,a.rng,a.seed]))
                    x=subprocess.check_output([tool,edge,str(n),*p],text=True,env=env).strip().split(',')
                    assert len(x)==17,x
                    if ref and a.entries==4096:
                        assert x[:4]==[ref[w]for w in ['n','hits','hidden','target']],(ds,name,x[:4],ref)
                    return x
                panel=list(pool.map(work,a.modes))
                assert len({x[15]for x in panel})==1
                assert len({x[14]for x,m in zip(panel,a.modes)if m!=10})<=1
                for m,x in zip(a.modes,panel):
                    print(ds,name,n-n//3,labels[m],a.delay,a.packed,a.repair,a.entries,a.rng,a.seed,*x,r['edge_sha256'],exe_sha,sep=',',file=out,flush=True)
                print(ds,name,*(x[4]for x in panel),flush=True)
if __name__=='__main__':simulate(args())
