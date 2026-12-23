"""Re-run only the Berti-dependent arm, retaining every untreated reference."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os,subprocess,json,csv,hashlib,argparse,sys
V=Path(__file__).resolve().parent
root=V.parent
W=root/'scratch/valid'
sys.path.insert(0,str(root/'correction'))
from panel import getinputs,compile_mapper,extract,D,sha,names
def run():
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--jobs',type=int,default=2)
    cmd.add_argument('--sources',nargs='+',default=['pilot','graph'])
    cmd.add_argument('--modes',nargs='+',default=['raw','byte'])
    cmd.add_argument('--tag',default='graphs')
    a=cmd.parse_args()
    wd=W/a.tag;wd.mkdir(parents=True,exist_ok=True)
    tool=compile_mapper()
    sources={n:(p,h)for n,p,h in getinputs()}
    exe=W/'bound/guard'
    with (V/(a.tag+'.csv')).open('w')as out,ThreadPoolExecutor(a.jobs)as pool:
        print('source,case,mode,trace_sha,instructions,cycles,errors,conditional,l1miss,l2miss,llcmiss,pf1,pf2,use1,use2,old_instructions,old_cycles,old_sha,reference_instructions,reference_cycles,reference_sha,roi_sha,exe_sha',file=out,flush=True)
        for tag in a.sources:
            ref={(r['case'],r['mode'],r['config']):r for r in csv.DictReader((D/(tag+'_timing.csv')).open())}
            maps={(r['case'],r['mode']):r for r in csv.DictReader((D/(tag+'_map.csv')).open())}
            for case in dict.fromkeys(n for n,k in maps):
                work=wd/case
                info=extract(tool,case,*sources[case],work,0,1008192)
                (work/'map.log').write_text('\n'.join(info)+'\n')
                def execute(k):
                    material=work/(k+'.trace')
                    assert sha(material)==maps[case,k]['trace']
                    stats=work/(k+'.json');log=work/(k+'.log')
                    with log.open('w')as f:
                        subprocess.run([exe,'--hide-heartbeat','-w','150000','-i','850000','--json',stats,material],cwd=work,stdout=f,stderr=f,check=True)
                    assert 'Simulation complete CPU 0'in log.read_text()
                    roi=json.loads(stats.read_text())[0]['roi'];c=roi['cores'][0]
                    assert 850000<=c['instructions']<=850008
                    v=[c['instructions'],c['cycles'],sum(c['mispredict'].values()),c['mispredict']['BRANCH_CONDITIONAL']]
                    v.extend(roi[cache]['LOAD']['miss'][0]for cache in ['cpu0_L1D','cpu0_L2C','LLC'])
                    v.extend(roi[cache][key]for key in ('prefetch issued','useful prefetch')for cache in ('cpu0_L1D','cpu0_L2C'))
                    return v,hashlib.sha256(json.dumps(roi,sort_keys=True).encode()).hexdigest()
                active={}
                for k in a.modes:
                    if (case,k)in maps:active.setdefault(maps[case,k]['trace'],k)
                done=dict(zip(active,pool.map(execute,active.values())))
                for k in a.modes:
                    if (case,k)not in maps:continue
                    original=maps[case,k]['trace']
                    stats,h=done[original]
                    if k=='identity'and 'raw'in a.modes:assert h==done[maps[case,'raw']['trace']][1]
                    old=ref[case,k,names[1]];untreated=ref[case,k,names[0]]
                    earlier=[r[key]for r in (old,untreated)for key in ('instructions','cycles','roi_sha')]
                    print(tag,case,k,original,*stats,*earlier,h,sha(exe),sep=',',file=out,flush=True)
                    print(case,k,int(old['cycles']),stats[1],h==old['roi_sha'],flush=True)
                for p in work.glob('*.trace'):p.unlink()
if __name__=='__main__':run()
