"""Repeat branch-timing interventions only on the changed prefetch arm."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,json,csv,hashlib,subprocess,sys,argparse,struct
V=Path(__file__).resolve().parent
root=V.parent
W=root/'scratch/valid'
sys.path.insert(0,str(root/'correction'))
from panel import getinputs,extract,D,sha,names
def run():
    q=argparse.ArgumentParser()
    q.add_argument('--jobs',default=1,type=int)
    q.add_argument('--tags',nargs='+',default=['triangle','triangle2','ip_gms','ip_ligra','ip_cf','ip_dan'])
    q.add_argument('--out',default='resolve')
    q.add_argument('--regen',action='store_true')
    a=q.parse_args()
    sources={n:(p,h)for n,p,h in getinputs()}
    wd=W/a.out;wd.mkdir(parents=True,exist_ok=True)
    tool=wd/'remap'
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3',D/'map.cc','-o',tool],check=True)
    with (V/(a.out+'.csv')).open('w')as f,ThreadPoolExecutor(a.jobs)as pool:
        print('set,case,skip,prf,early,mode,reference_inst,reference_cycles,instructions,cycles,completed,conditional,dib,blocked,pretransfer,posttransfer,llcmiss,trace_sha,roi_sha,exe_sha,event_sha',file=f,flush=True)
        for tag in a.tags:
            old=list(csv.DictReader((D/(tag+'_timing_detail.csv')).open()))
            n=old[0]['case'];skip=int(old[0]['skip']);where=wd/tag
            info=extract(tool,n,*sources[n],where,skip,1008192)
            exe=W/'bound'/('ip'if tag.startswith('ip_')else 'monitor')
            def sim(r):
                k=r['mode'];prf=r['prf'];early=r['early']
                assert r['case']==n and r['config']==names[0]
                trace=where/(k+'.trace');assert r['trace_sha']==sha(trace)
                def file(ext):return where/(k+'_'+prf+'_'+early+'.'+ext)
                env=dict(os.environ,PAIR_PRF=prf,PAIR_LOG=str(file('hit')));env.pop('PAIR_EARLY',None)
                if early=='1':env['PAIR_EARLY']='1'
                if not a.regen:
                    with file('log').open('w')as log:
                        subprocess.run([exe,'--hide-heartbeat','-w','150000','-i','850000','--json',file('json'),trace],cwd=where,stdout=log,stderr=log,env=env,check=True)
                assert 'Simulation complete CPU 0'in file('log').read_text()
                j=json.loads(file('json').read_text())[0]['roi'];c=j['cores'][0]
                records=list(struct.iter_unpack('<QQ4I',file('hit').read_bytes()))
                assert all(t[4]<=u[2]and t[0]<u[0]for t,u in zip(records,records[1:]))
                v=[t for t in records if t[5]&1]
                assert len(v)<=c['mispredict']['BRANCH_CONDITIONAL']<=len(v)+1
                assert 850000<=c['instructions']<=850008
                assert early=='0'or all(t[4]==t[3]for t in v)
                digest=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
                print(tag,k,prf,early,c['cycles'],digest[:10],flush=True)
                return [tag,n,skip,prf,early,k,r['instructions'],r['cycles'],c['instructions'],c['cycles'],len(records),len(v),sum(bool(t[5]&16)for t in v),sum(t[4]-t[2]for t in v),sum(t[3]-t[2]for t in v),sum(t[4]-t[3]for t in v),j['LLC']['LOAD']['miss'][0],r['trace_sha'],digest,sha(exe),sha(file('hit'))],v
            frontier=[r for r in old if r['config']==names[0]]
            for i in range(0,len(frontier),2):
                a0,b0=pool.map(sim,frontier[i:i+2])
                arow,ar=a0;brow,br=b0
                assert arow[5]=='raw'and brow[5]=='byte'
                assert arow[1:5]==brow[1:5]
                assert all((t[0],t[1],t[5]&7)==(u[0],u[1],u[5]&7)for t,u in zip(ar,br))
                for row in (arow,brow):print(*row,sep=',',file=f,flush=True)
            for p in where.glob('*.trace'):p.unlink()
if __name__=='__main__':run()
