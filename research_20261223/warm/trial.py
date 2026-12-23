from build_warm import root,out,names,sha,F
import argparse,csv,os,re,json,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=root/'scratch/timed'
default=['tango','whiskey','merced','arizona','sierra.a.3']
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='steer')
    p.add_argument('--cases',nargs='+',default=['tango'])
    p.add_argument('--source',default='native')
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--trials',nargs='+',default=['010','110','011','111','012','112'])
    p.add_argument('--nopref',action='store_true');p.add_argument('--regen',action='store_true')
    p.add_argument('--frames',action='store_true')
    p.add_argument('--remap',help='relative directory in scratch/warm containing a <case>.map file')
    a=p.parse_args()
    if a.remap:assert a.frames
    cfg=names[0 if a.nopref else 1]
    wd=out/a.tag;wd.mkdir(parents=True,exist_ok=True)
    src=S/a.source
    lookup={(r['case'],int(r['id'])):r for r in csv.DictReader((root/'timed'/(a.source+'.csv')).open())}
    def sim(task):
        case,k=task
        pre,post,mode=map(int,k)
        def f(ext):return wd/(case+'_'+k+'.'+ext)
        def input_file(arm,ext):return src/(case+'_20_'+str(9*arm)+'.'+ext)
        env=dict(os.environ,PRE=k[0],POST=k[1],STEER=k[2],TAPE_A=str(input_file(0,'bp')),TAPE_B=str(input_file(1,'bp')),METRICS=str(f('txt')),PAIR_LOG=str(f('hit')))
        for key in ['PAIR_EARLY','PAIR_PRF']:env.pop(key,None)
        for v in ['REMAP','MAPLOG']:env.pop(v,None)
        exe=out/cfg
        if a.frames:
            exe=out/'frames'/cfg
            env['MAPLOG']=str(f('map'))
            if a.remap:env['REMAP']=str(out/a.remap/(case+'.map'))
        command=[exe,'--hide-heartbeat','-w','500000','-i','1000000','--json',f('json'),S/(case+'.trace')]
        if not a.regen:
            with f('log').open('w')as log:subprocess.run(command,env=env,cwd=wd,stdout=log,stderr=log,check=True)
        contents=f('log').read_text()
        assert 'Simulation complete CPU 0'in contents
        warm,cycles=map(int,re.search(r'Warmup complete CPU 0 instructions: (\d+) cycles: (\d+)',contents).groups())
        j=json.loads(f('json').read_text())[0]['roi'];c=j['cores'][0]
        digest=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
        record=f('txt').read_text().strip().split(',')
        if not a.nopref and not a.remap and pre==post and mode==0:
            assert j==json.loads(input_file(post,'json').read_text())[0]['roi']
            assert sha(f('hit'))==lookup[case,post*9]['miss_sha']
        if mode==1:assert record[8]==record[11]
        assert 500000<=warm<=500008 and 1000000<=c['instructions']<=1000008
        fields=[a.source,case,cfg,pre,post,mode,warm,cycles,c['instructions'],c['cycles'],sum(c['mispredict'].values()),c['mispredict']['BRANCH_CONDITIONAL'],*record]
        fields+=[j[key]['LOAD']['miss'][0]for key in ('cpu0_L1I','cpu0_L1D','cpu0_L2C','LLC','cpu0_STLB')]
        fields+=[j[cache][ev]for cache in ('cpu0_L1D','cpu0_L2C')for ev in ('prefetch issued','useful prefetch','miss latency')]
        fields+=[sum(d['RQ ROW_BUFFER_'+z]for d in j['DRAM'])for z in ('HIT','MISS')]
        fields+=[sha(exe),sha(f('hit')),digest]
        print(case,k,warm,cycles,c['cycles'],record[7:12],record[12],digest[:10],flush=True)
        return fields
    with (F/(a.tag+'.csv')).open('w')as outcsv,ThreadPoolExecutor(a.jobs)as pool:
        print('source,case,cfg,pre,post,mode,warm_ret,warm_cycles,inst,cycles,misses,cond,branches,fetched,warm,warm_cond,lastcycle,warm_stop,tail,changed_answers,changed_stops,warm_miss,natural_stops,altered_stops,fetch_fingerprint,roi_directions,icache,dcache,l2,llc,stlb,ipf1,upf1,mlat1,ipf2,upf2,mlat2,mem_hit,mem_miss,exe_sha,miss_sha,roi_sha',file=outcsv,flush=True)
        for case in a.cases:
            for k in (0,9):
                r=lookup[case,k]
                assert sha(S/(case+'.trace'))==r['trace_sha']
                assert sha(src/(case+'_20_'+str(k)+'.bp'))==r['predict_sha']
            for row in pool.map(sim,[(case,t)for t in a.trials]):print(*row,sep=',',file=outcsv,flush=True)
if __name__=='__main__':main()
