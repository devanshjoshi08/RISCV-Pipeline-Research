"""Control endogenous prediction changes while varying memory prefetching."""
from build_freeze import root,sha,F,names,out
import argparse,os,csv,json,subprocess,struct,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=root/'scratch/timed'
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--cases',nargs='+',default=['tango','whiskey','merced'])
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--source',default='native')
    p.add_argument('--tag',default='test')
    p.add_argument('--regen',action='store_true')
    a=p.parse_args()
    wd=out/a.tag
    wd.mkdir(parents=True,exist_ok=True)
    src=S/a.source
    inputs={(r['case'],int(r['id'])):r for r in csv.DictReader((root/'timed'/(a.source+'.csv')).open())}
    labels=['base','fix','harm','both','original']
    def launch(task):
        case,cfg,mode=task
        def original(k,ext):
            return src/(case+'_20_'+str(k)+'.'+ext)
        def local(ext):
            return wd/(case+'_'+cfg+'_'+labels[mode]+'.'+ext)
        exe=out/cfg
        trace=S/(case+'.trace')
        env=dict(os.environ,MODE=str(mode),BASE=str(original(0,'bp')),CHALLENGE=str(original(9,'bp')),FROZEN=str(local('txt')),PAIR_LOG=str(local('hit')))
        for v in ['PAIR_EARLY','PAIR_PRF']:env.pop(v,None)
        cmd=[exe,'--hide-heartbeat','-w','500000','-i','1000000','--json',local('json'),trace]
        if not a.regen:
            with local('log').open('w')as log:subprocess.run(cmd,cwd=wd,env=env,stdout=log,stderr=log,check=True)
        assert 'Simulation complete CPU 0'in local('log').read_text()
        roi=json.loads(local('json').read_text())[0]['roi'];c=roi['cores'][0]
        assert 1000000<=c['instructions']<=1000008
        bp,fix,harm,mod,tail=map(int,local('txt').read_text().split(','))
        assert mod==[0,fix,harm,fix+harm,0][mode]
        if mode in (0,4)and cfg==names[1]:
            z=9 if mode==4 else 0
            assert tail==0
            assert roi==json.loads(original(z,'json').read_text())[0]['roi']
            assert sha(local('hit'))==inputs[case,z]['miss_sha']
        records=list(struct.iter_unpack('<QQ4I',local('hit').read_bytes()))
        assert all(x[0]<y[0]and x[4]<=y[2]for x,y in zip(records,records[1:]))
        cond=[u for u in records if u[5]&1]
        issue=[u for u in cond if ((u[5]>>1)^(u[5]>>2))&1]
        assert len(cond)<=c['mispredict']['BRANCH_CONDITIONAL']<=len(cond)+1
        def miss(k):return roi[k]['LOAD']['miss'][0]
        fields=[a.source,case,cfg,labels[mode],c['instructions'],c['cycles'],bp,fix,harm,mod,tail,sum(c['mispredict'].values()),len(cond),len(issue)]
        def span(v):return sum(u[4]-u[2]for u in v)
        fields+=[span(records),span(cond),span(issue),sum(u[3]-u[2]for u in cond)]
        fields+=[miss(k)for k in ['cpu0_L1I','cpu0_L1D','cpu0_L2C','LLC','cpu0_STLB']]
        fields+=[roi[k][ev] for k in ('cpu0_L1D','cpu0_L2C')for ev in ('prefetch issued','useful prefetch','useless prefetch','miss latency')]
        fields+=[sum(d['RQ ROW_BUFFER_'+key]for d in roi['DRAM'])for key in ['HIT','MISS']]
        fields+=[sha(exe),sha(local('hit')),hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()]
        print(*fields[1:6],mod,tail,flush=True)
        return fields
    with (F/(a.tag+'.csv')).open('w') as csvfile,ThreadPoolExecutor(a.jobs)as pool:
        print('source,case,cfg,code,inst,cycles,branches,corrections,damage,changed,end_fallback,all_miss,cond,dir,block,cond_block,dir_block,cond_predecode,icache,dcache,l2,llc,stlb,ipf1,upf1,xpf1,mlat1,ipf2,upf2,xpf2,mlat2,mem_hit,mem_miss,exe_sha,miss_sha,roi_sha',file=csvfile,flush=True)
        for case in a.cases:
            for k in (0,9):
                r=inputs[case,k]
                assert sha(S/(case+'.trace'))==r['trace_sha']
                assert sha(src/(case+'_20_'+str(k)+'.bp'))==r['predict_sha']
            tasks=[(case,cfg,k)for cfg in names[::-1]for k in ([0,4,3,1,2]if cfg==names[1]else [0,3,1,2])]
            for fields in pool.map(launch,tasks):print(*fields,sep=',',file=csvfile,flush=True)
if __name__=='__main__':run()
