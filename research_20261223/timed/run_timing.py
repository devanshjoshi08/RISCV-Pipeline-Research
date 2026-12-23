from compose import champ,root,T,W
from pathlib import Path
import csv,struct,json,gzip,os,subprocess,hashlib,argparse
from concurrent.futures import ThreadPoolExecutor
cases=['arizona','sierra.a.3','tango','whiskey','merced']
def prefix(name,n):
    p=W/(name+'.trace')
    r=next(r for r in csv.DictReader((root/'inputs/gtrace_v2_prefix.csv').open())if r['name']==name)
    src=root/'scratch/traces/gtrace_v2'/r['path']
    assert champ.sha(src)==r['sha256']
    with gzip.open(src)as f:
        data=f.read(n*64)
    assert len(data)==n*64
    if p.exists():assert p.read_bytes()==data
    else:p.write_bytes(data)
    return p
def fetch_records(p):return struct.iter_unpack('<Q4I8B',p.read_bytes())
def execute(params):
    wd,name,trace,cfg,banks,model,a=params
    key=wd/(name+'_'+str(banks)+'_'+str(model))
    def keyfile(ext):return Path(str(key)+'.'+ext)
    exe=W/str(banks)/cfg
    if a.bounded:
        assert not a.nopref and a.tag.startswith('bounded_')
        exe=root/'scratch/valid/bound'/('timed'+str(banks))
    env=dict(os.environ,CHOICES=str(a.mode),GATE=str(model),GATE_LOG=str(keyfile('gate')),TIMED_TOTAL=str(keyfile('count')),TIMED_RECORD=str(keyfile('bp')),PAIR_LOG=str(keyfile('hit')),SLOTS=str(a.slots),SHIFT=str(a.delay),DRAW_SEED=str(a.seed),FIXED=str(int(a.fixed)),IMMEDIATE='0')
    for k in ['PAIR_EARLY','PAIR_PRF','CUT','END','EVENTS','HITS']:env.pop(k,None)
    command=[exe,'--hide-heartbeat','-w','500000','-i','1000000','--json',keyfile('json'),trace]
    if not a.regen:
        with keyfile('log').open('w') as log:subprocess.run(command,stdout=log,stderr=log,cwd=wd,check=True,env=env)
    assert 'Simulation complete CPU 0'in keyfile('log').read_text()
    j=json.loads(keyfile('json').read_text())[0]['roi'];c=j['cores'][0]
    assert 1000000<=c['instructions']<=1000008
    count,limit,n,head,maxq,calls=map(int,keyfile('count').read_text().split(','))
    policy,bits,attempts,probes,denials,affected,seen,hits,trained,evict=keyfile('gate').read_text().strip().split(',')
    assert int(seen)==head and keyfile('bp').stat().st_size==32*n
    assert 1500000<=count<1508192
    samples=list(fetch_records(keyfile('bp')))
    roi=[s for s in samples if 500000<=s[1]<1500000]
    admitted=[s for s in roi if s[4]]
    if not a.fixed:
        assert all(z[3] and z[4]>=z[3]+a.delay and z[3]>=z[2]for z in admitted)
        assert [z[4]for z in admitted]==sorted(z[4]for z in admitted)
        assert all(x[4]<y[4]for x,y in zip(admitted,admitted[a.slots:]))
    # Freeze the same ordinal interval regardless of overdraw at phase boundaries.
    details=struct.iter_unpack('<QQ4I',keyfile('hit').read_bytes())
    blocked=[row for row in details if 500000<=row[0]<1500000 and row[5]&1]
    errors={(z[1],z[0])for z in roi if z[5]!=z[10]}
    direction=[z for z in blocked if ((z[5]>>1)^(z[5]>>2))&1]
    assert all((z[0],z[1])in errors for z in direction)
    # An instruction from this ordinal interval may still belong to fast warmup.
    assert len(direction)<=len(errors)<=len(direction)+sum(z[9]for z in roi)+1
    pure=[s for s in blocked if not ((s[5]>>1)^(s[5]>>2))&1]
    output=[name,cfg,banks,model,policy,bits,a.mode,a.seed,a.slots,a.delay,int(a.fixed),c['instructions'],c['cycles'],len(roi),sum(z[5]!=z[6] for z in roi),len(errors),sum(z[10]!=z[6]for z in roi),sum(z[9]for z in roi),c['mispredict']['BRANCH_CONDITIONAL'],sum(c['mispredict'].values()),len(direction),len(pure),sum(s[4]-s[2]for s in direction),sum(s[4]-s[2]for s in pure),j['LLC']['LOAD']['miss'][0],count,limit,maxq,len(roi)-len(admitted),max((z[4]-z[2]for z in admitted),default=0),attempts,probes,denials,affected,trained,evict,calls,champ.sha(trace),champ.sha(exe),champ.sha(keyfile('bp')),champ.sha(keyfile('hit'))]
    print(name,banks,model,'cycles',c['cycles'],'direction misses',len(errors),'peak pending',maxq,flush=True)
    return output,keyfile('bp')
def verify_stream(path,name,model,a):
    ed=root/'scratch/edges/gtrace_v2'/(name+'.edge')
    rows=csv.DictReader((root/'frontend/gtrace_v2_census.csv').open())
    assert champ.sha(ed)==next(v['edge_sha256']for v in rows if v['name']==name)
    cond=((pc,n,y) for pc,dst,start,n,k,y,_,__ in struct.iter_unpack('<QQQI4B',ed.read_bytes())if k==2)
    stream=fetch_records(path)
    cnt=0
    for r in stream:
        x=next(cond)
        assert (r[0],r[1],r[5])==x,(name,r,x)
        cnt+=1
    assert cnt*32==path.stat().st_size
    if a.fixed:
        exe=root/'scratch/witness/active/replay'
        p1=Path(str(path)+'.converted');p2=Path(str(path)+'.answers')
        subprocess.run([exe,'convert',ed,p1],check=True)
        env=dict(os.environ,GATE=str(model),GATE_LOG=str(path)+'.offline_gate')
        subprocess.run([exe,'run',p1,p2,'64',str(a.mode),str(a.seed),'0','0','0'],env=env,check=True,stdout=subprocess.DEVNULL)
        other=struct.iter_unpack('<I4Bh2BI',p2.read_bytes());eq=0
        for r,b in zip(fetch_records(path),other):
            assert (r[1],r[5],r[6],r[8],r[11],r[12])==(b[0],b[1],b[2],b[4],b[6],b[7])
            eq+=1
        assert eq==cnt;p1.unlink();p2.unlink()
def main():
    q=argparse.ArgumentParser()
    q.add_argument('--cases',nargs='+',default=cases)
    q.add_argument('--panels',nargs='+',default=['20.0','20.9'])
    q.add_argument('--fixed',action='store_true');q.add_argument('--nopref',action='store_true')
    q.add_argument('--bounded',action='store_true')
    q.add_argument('--regen',action='store_true')
    q.add_argument('--seed',type=int,default=0);q.add_argument('--mode',type=int,default=4)
    q.add_argument('--slots',type=int,default=1);q.add_argument('--delay',type=int,default=2)
    q.add_argument('--jobs',type=int,default=2);q.add_argument('--tag',default='feedback')
    a=q.parse_args()
    wd=W/a.tag;wd.mkdir(exist_ok=True,parents=True)
    cfg=champ.names[0 if a.nopref else 1]
    with (T/(a.tag+'.csv')).open('w')as f, ThreadPoolExecutor(a.jobs)as jobs:
        print('case,cfg,banks,id,policy,bits,mode,seed,slots,delay,fixed,instructions,cycles,branches,errors,issued,forced,warm_tail,conditional_misp,core_misp,dir_done,target_done,dir_span,target_span,llcmiss,fetched,warm,peak,untrained,max_delay,attempts,probes,denied,affected,trained,replaced,draws,trace_sha,exe_sha,predict_sha,miss_sha',file=f,flush=True)
        for name in a.cases:
            trace=prefix(name,1508192)
            batch=[(wd,name,trace,cfg,*map(int,k.split('.')),a)for k in a.panels]
            for output,p in jobs.map(execute,batch):
                verify_stream(p,name,output[3],a)
                print(*output,sep=',',file=f,flush=True)
if __name__=='__main__':main()
