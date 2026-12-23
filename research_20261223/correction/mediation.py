"""Controlled interventions on branch-resolution timing and register capacity."""
from build import work,names,sha
from monitor import out
from panel import D,getinputs,compile_mapper,extract
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os,csv,json,struct,statistics,subprocess,hashlib,argparse
def decode(data):
    return list(struct.iter_unpack('<QQ4I',data))
def run():
    a=argparse.ArgumentParser()
    a.add_argument('--case',default='GMS-gms.triangle_count.soc')
    a.add_argument('--tag',default='triangle')
    a.add_argument('--skip',type=int,default=0)
    a.add_argument('--prf',nargs='+',type=int,default=[288,192,512])
    a.add_argument('--jobs',type=int,default=2)
    a.add_argument('--regen',action='store_true')
    a.add_argument('--pilot',action='store_true')
    a.add_argument('--noearly',action='store_true')
    a.add_argument('--bypass-ip',action='store_true')
    r=a.parse_args()
    if r.bypass_ip:
        assert not r.pilot and r.tag.startswith('ip')
        from ip import out as binary
    else:
        binary=out
    raw={n:(p,h)for n,p,h in getinputs()}
    pilot={(row['config'],row['mode']):row for row in csv.DictReader((D/'pilot_timing.csv').open())if row['case']==r.case} if r.pilot else {}
    wd=work/'timings'/r.tag;wd.mkdir(exist_ok=True,parents=True)
    tool=compile_mapper()
    info=extract(tool,r.case,*raw[r.case],wd,r.skip,1008192)
    (wd/'map.log').write_text('\n'.join(info)+'\n')
    input_digest={k:sha(wd/(k+'.trace'))for k in ('raw','byte')}
    def trial(args):
        prf,early,cfg,k=args
        key=f'{prf}_{int(early)}_{cfg}_{k}'
        stats=wd/(key+'.json');trace=wd/(key+'.bin');log=wd/(key+'.log')
        env=dict(os.environ,PAIR_PRF=str(prf),PAIR_LOG=str(trace));env.pop('PAIR_EARLY',None)
        if early:env['PAIR_EARLY']='1'
        if not r.regen:
            command=[binary/cfg,'--hide-heartbeat','-w','150000','-i','850000','--json',stats,wd/(k+'.trace')]
            with log.open('w')as f:subprocess.run(command,env=env,stdout=f,stderr=f,cwd=wd,check=True)
        assert 'Simulation complete CPU 0'in log.read_text()
        j=json.loads(stats.read_text())[0]['roi'];c=j['cores'][0]
        assert 850000<=c['instructions']<=850008
        records=decode(trace.read_bytes())
        assert all(i[0]<k1[0] and i[4]<=k1[2]for i,k1 in zip(records,records[1:]))
        assert all(0<=v[2]<=v[3]<=v[4]<=c['cycles']+1 for v in records)
        v=[row for row in records if row[5]&1]
        assert len(v)<=c['mispredict']['BRANCH_CONDITIONAL']<=len(v)+1
        assert not early or all(t[4]==t[3]for t in v)
        digest=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
        if pilot and not early and prf==288:assert pilot[cfg,k]['roi_sha']==digest,(cfg,k,'guard mismatch')
        print(key,len(v),c['cycles'],flush=True)
        fields=[r.case,r.skip,prf,int(early),cfg,k,c['instructions'],c['cycles'],len(records),len(v),sum(bool(t[5]&16)for t in v),
                sum(t[3]-t[2]for t in v),sum(t[4]-t[3]for t in v),sum(t[4]-t[2]for t in v),
                sum(t[4]-t[2]for t in records),j['LLC']['LOAD']['miss'][0],j['cpu0_L1D']['LOAD']['miss'][0],
                j['cpu0_L2C']['LOAD']['miss'][0],input_digest[k],sha(trace),digest]
        return key,fields,v
    with (D/(r.tag+'_timing_detail.csv')).open('w')as f,(D/(r.tag+'_common.csv')).open('w')as g, ThreadPoolExecutor(r.jobs)as pool:
        print('case,skip,prf,early,config,mode,instructions,cycles,completed_misses,conditional,dib,fetch_decode,decode_execute,conditional_blocked,all_blocked,llcmiss,l1miss,l2miss,trace_sha,events_sha,roi_sha',file=f,flush=True)
        print('case,skip,prf,early,config,common,new_order,raw_order,added_fetch_decode,added_decode_execute,added_total,more_50,less_50,aligned_events_sha',file=g,flush=True)
        for prf in r.prf:
            for early in ([False,True]if prf==288 and not r.noearly else [False]):
                for cfg in names:
                    results=list(pool.map(trial,[(prf,early,cfg,k) for k in ['raw','byte']]))
                    for _,fields,_ in results:print(*fields,sep=',',file=f,flush=True)
                    a,b=[v[2]for v in results]
                    x=[(p[0],p[1],p[5]&7)for p in a];y=[(p[0],p[1],p[5]&7)for p in b]
                    n=min(len(x),len(y))
                    assert x[:n]==y[:n],(cfg,prf,early,'miss stream changed')
                    d=[(q[3]-q[2])-(p[3]-p[2])for p,q in zip(a,b)]
                    e=[(q[4]-q[3])-(p[4]-p[3])for p,q in zip(a,b)]
                    h=hashlib.sha256(str(x[:n]).encode()).hexdigest()
                    print(r.case,r.skip,prf,int(early),cfg,n,len(y),len(x),sum(d),sum(e),sum(d)+sum(e),sum(u>50 for u in e),sum(u< -50 for u in e),h,sep=',',file=g,flush=True)
    for path in wd.glob('*.trace'):path.unlink()
if __name__=='__main__':run()
