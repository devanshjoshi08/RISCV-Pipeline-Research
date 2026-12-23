from build_freeze import root,sha,F,names,out
import argparse,subprocess,hashlib,struct,json,os,csv
from concurrent.futures import ThreadPoolExecutor
S=root/'scratch/timed'
sample=struct.Struct('<Q4I8B')
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--case',default='tango')
    p.add_argument('--source',default='native')
    p.add_argument('--tag',default='edge')
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--regen',action='store_true')
    p.add_argument('--ref',default='test')
    p.add_argument('--prefix',type=int,default=505000)
    a=p.parse_args()
    wd=out/a.tag;wd.mkdir(exist_ok=True,parents=True)
    case=a.case
    ref={(r['cfg'],r['code']):r for r in csv.DictReader((F/(a.ref+'.csv')).open())if r['case']==case and r['source']==a.source}
    src=S/a.source
    def data(k):return (src/(case+'_20_'+str(k)+'.bp')).read_bytes()
    base,alt=data(0),data(9)
    x=list(sample.iter_unpack(base));y=list(sample.iter_unpack(alt))
    assert all((r[0],r[1],r[5],r[7])==(s[0],s[1],s[5],s[7])for r,s in zip(x,y))
    changes=[(k,t[1],int(t[5]==u[10]))for k,(t,u) in enumerate(zip(x,y))if 500000<=t[1]<a.prefix and t[10]!=u[10]]
    print(case,changes,flush=True)
    assert 0<len(changes)<=20 and len(x)==len(y)
    assert all(r[10]==s[10]for r,s in zip(x,y)if r[1]>=1500000)
    items=[]
    def record(k,initial,data):
        path=wd/(str(k)+'.bp')
        if path.exists():assert path.read_bytes()==data
        else:path.write_bytes(data)
        items.append((k,initial,path))
    record(-1,'original',alt)
    point=next(k for k,z in enumerate(x)if z[1]>=500000)
    stream=bytearray(base[:32*point]+alt[32*point:])
    record(0,'warm',stream)
    for i,(k,n,good) in enumerate(changes):
        stream[k*32:(k+1)*32]=base[k*32:(k+1)*32]
        record(i+1,'harm'if good else 'fix',stream)
    def sim(item):
        cfg,(k,kind,path)=item
        def f(ext):return wd/(cfg+'_'+str(k)+'.'+ext)
        env=dict(os.environ,MODE='0',BASE=str(path),CHALLENGE=str(path),FROZEN=str(f('txt')),PAIR_LOG=str(f('hit')))
        for key in ['PAIR_EARLY','PAIR_PRF']:env.pop(key,None)
        command=[out/cfg,'--hide-heartbeat','-w','500000','-i','1000000','--json',f('json'),S/(case+'.trace')]
        if not a.regen:
            with f('log').open('w')as log:subprocess.run(command,env=env,cwd=wd,stdout=log,stderr=log,check=True)
        assert 'Simulation complete CPU 0'in f('log').read_text()
        j=json.loads(f('json').read_text())[0]['roi'];c=j['cores'][0]
        sha_j=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
        if (k==-1 and cfg==names[1]) or k==len(changes):
            orig=ref[cfg,'both' if k>=0 else 'original']
            assert orig['roi_sha']==sha_j and orig['miss_sha']==sha(f('hit'))
        log=list(struct.iter_unpack('<QQ4I',f('hit').read_bytes()))
        hits=[e for e in log if e[5]&1]
        bp,fix,harm,m,end=map(int,f('txt').read_text().split(','))
        assert not (fix or harm or m)
        vals=[case,cfg,k,changes[k-1][1]if k>0 else 0,kind,bp,end,c['instructions'],c['cycles'],len(log),len(hits)]
        def span(rows):return sum(u[4]-u[2]for u in rows)
        vals+=[span(log),span(hits),sum(u[3]-u[2]for u in hits)]
        vals+=[j[key]['LOAD']['miss'][0]for key in ('cpu0_L1I','cpu0_L1D','cpu0_L2C','LLC','cpu0_STLB')]
        vals+=[j[cache][ev]for cache in ('cpu0_L1D','cpu0_L2C')for ev in ('prefetch issued','useful prefetch','miss latency')]
        vals+=[sum(d['RQ ROW_BUFFER_'+q]for d in j['DRAM'])for q in ('HIT','MISS')]
        vals+=[sha(path),sha(out/cfg),sha(f('hit')),sha_j]
        print(*vals[:13],flush=True)
        return vals
    with (F/(a.tag+'.csv')).open('w')as g,ThreadPoolExecutor(a.jobs)as pool:
        print('case,cfg,k,id,kind,branches,tail,inst,cycles,misses,cond,block,cond_block,cond_predecode,icache,dcache,l2,llc,stlb,ipf1,upf1,mlat1,ipf2,upf2,mlat2,mem_hit,mem_miss,direction_sha,exe_sha,miss_sha,roi_sha',file=g,flush=True)
        for row in pool.map(sim,[(c,item)for c in names[::-1]for item in items]):print(*row,sep=',',file=g,flush=True)
if __name__=='__main__':run()
