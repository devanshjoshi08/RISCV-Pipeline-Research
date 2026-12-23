"""Keep static ordinal coverage and separate recovery sources from phase effects."""
import argparse,os,json,csv,struct,subprocess,gzip,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from link import champ,W,root,D
def rows(path):return list(csv.DictReader(path.open()))
def trace(a,name):
    source='gtrace_last' if a.last else 'gtrace_v2'
    manifest='gtrace_last.csv' if a.last else 'gtrace_v2_prefix.csv'
    x=next(t for t in rows(root/'inputs'/manifest) if t['name']==name)
    src=root/'scratch/traces'/source/x['path']
    assert champ.sha(src)==x['sha256']
    length=a.start+a.n+8192
    p=W/(source+'_'+name+'_'+str(length)+'.trace')
    with gzip.open(src)as f:v=f.read(64*length)
    assert len(v)==64*length
    if p.exists():assert p.read_bytes()==v
    else:p.write_bytes(v)
    return p,hashlib.sha256(v).hexdigest()
def run_one(a,name,path,digest,k,out):
    f=lambda ext:out/(name+'_'+str(k)+'.'+ext)
    exe=W/(("short-" if a.compact else "")+champ.names[int(a.prefetch)])
    env=dict(os.environ)
    for v in ['NATIVE_FAST','STRONG_NT','INIT_INVALID','PAIR_PRF','PAIR_EARLY']:env.pop(v,None)
    for v in ['V_DETAIL','V_CHECK','V_WEAK_T']:env.pop(v,None)
    if a.compact:env['V_DETAIL']=str(f('detail'))
    if a.check:env['V_CHECK']='1'
    if a.weak:env['V_WEAK_T']='1'
    if a.strong:env['STRONG_NT']='1'
    if a.fast:env['NATIVE_FAST']='1'
    env.update(V_CUT=str(a.start),V_END=str(a.start+a.n),V_SLOTS=str(a.slots),V_LATENCY=str(a.delay),V_RESERVE=str(int(a.reserve)),V_MODE=str(k),V_RNG=str(a.rng),V_SEED=str(a.seed),V_OUT=str(f('bp')),V_STATS=str(f('stats')),PAIR_LOG=str(f('hit')))
    if not a.regen:
        cmd=[exe,'--hide-heartbeat','-w',str(a.start),'-i',str(a.n),'--json',f('json'),path]
        with f('log').open('w')as logfile:subprocess.run(cmd,stdout=logfile,stderr=logfile,cwd=out,env=env,check=True)
    assert 'Simulation complete CPU 0'in f('log').read_text()
    j=json.loads(f('json').read_text())[0]['roi'];c=j['cores'][0]
    assert a.n<=c['instructions']<=a.n+8
    stats=f('stats').read_text().strip().split(',')
    total,warm,events,queued,head,peak,peak_ctx,nctx,alloc=map(int,stats[:-2])
    assert a.start+a.n<=total<a.start+a.n+8192
    data=list(struct.iter_unpack('<QQQ4I8B',f('bp').read_bytes()))
    assert len(data)==events
    # (PC,actual target,returned target,id,fetch,completed,trained,
    #  taken,issued,always_taken,prediction,action,warm,tag_bank,tage)
    for x,y in zip(data,data[1:]):assert x[3]<y[3]and x[4]<=y[4]
    post=[r for r in data if r[3]>=a.start]
    pending=[r for r in post if r[11]or a.reserve]
    assert len(pending)==queued and nctx==sum(r[11]in (1,2)for r in pending[head:])
    assert not any(r[6]for r in pending[head:])
    for i,r in enumerate(pending[:head]):
        assert r[4]<=r[5] and r[5]>0
        at=max(r[5]+a.delay,pending[i-1][6]if i else 0,pending[i-a.slots][6]+1 if i>=a.slots else 0)
        assert r[6]==at,(name,i,r,at)
    roi=[r for r in post if r[3]<a.start+a.n]
    assert all(r[8]==bool(r[9]or r[10])and (r[12]==(r[3]<warm))and (r[2]or k==7 or not r[10])for r in roi)
    for r in roi:
        expected=1 if r[2]or k in (4,7) else ([1,0,2,3,1,2,0,1,2,4,4,4,4,4][k] if r[7] else (3 if k in (5,10) else 0))
        assert r[11]==expected
    diag=list(struct.iter_unpack('<QQ4I',f('hit').read_bytes()))
    assert all(x[4]<=y[2]and x[0]<y[0]for x,y in zip(diag,diag[1:]))
    cond=[r for r in diag if r[5]&1 and a.start<=r[0]<a.start+a.n]
    def missed(r):return r[7]!=r[8]or(r[8]and r[1]!=r[2])
    bad=[r for r in roi if not r[12]and missed(r)]
    assert len(cond)<=len(bad)<=len(cond)+1
    assert all(r[0]==s[1]and r[3]==s[0]and (s[5]&7)==(1+r[7]*2+r[8]*4)for r,s in zip(bad,cond))
    byclass=[0]*6
    for r,s in zip(bad,cond):
        group=0 if r[2]and r[7]!=r[8]else 1 if not r[2]else 2
        byclass[group]+=1;byclass[group+3]+=s[4]-s[2]
    obs=[r for r in roi if r[2]]
    stats_roi=[len(roi),len(obs),sum(not r[2]and r[7]for r in roi),sum(not r[2]and not r[7]for r in roi),sum(r[9]for r in roi),sum(r[7]!=r[8]for r in obs),sum(r[7]!=r[8]for r in obs if not r[9]),sum(r[7]!=r[10]for r in obs),sum(r[12]for r in roi),sum(bool(r[11])for r in roi),sum(r[11]==2 for r in roi),sum(r[11]==3 for r in roi)]
    values=[name,int(a.last),int(a.prefetch),k,a.start,a.n,a.delay,a.slots,a.rng,a.seed,int(a.strong),int(a.reserve),int(a.fast),c['instructions'],c['cycles'],sum(c['mispredict'].values()),c['mispredict']['BRANCH_CONDITIONAL'],*stats_roi,*byclass,*stats,j['LLC']['LOAD']['miss'][0],digest,champ.sha(exe),champ.sha(f('bp')),champ.sha(f('hit')),hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()]
    if a.compact:
        info=list(map(int,f('detail').read_text().strip().split(',')))
        assert info[2]==sum(r[11]==4 and r[6]!=0 for r in roi)
        assert info[2]==sum(info[3:])
        values.extend([int(a.weak),int(a.check),*info])
    print(name,k,c['cycles'],stats_roi[5],byclass[:3],peak_ctx,flush=True)
    return values
def main():
    q=argparse.ArgumentParser()
    q.add_argument('--cases',nargs='+',default=['tango','bravo','arizona','merced'])
    q.add_argument('--modes',type=int,nargs='+',default=[0,1,2,3,4,5])
    for k,v in [('start',500000),('n',1000000),('slots',1),('delay',2),('rng',4),('seed',0),('jobs',1)]:q.add_argument('--'+k,type=int,default=v)
    for k in ['reserve','last','strong','fast','prefetch','regen','compact','check','weak']:q.add_argument('--'+k,action='store_true')
    q.add_argument('--tag',default='pilot')
    a=q.parse_args()
    assert a.compact or (not a.weak and not a.check and max(a.modes)<9)
    assert not(a.weak and a.strong)
    out=W/a.tag;out.mkdir(exist_ok=True)
    fields='case,last,prefetch,mode,start,n,delay,slots,rng,seed,strong,reserve,fast,instructions,cycles,miss,cond,roi,hits,missed_t,hidden,forced,hit_err,hit_clean,hit_raw,warm_roi,eligible,tag_only,small,blocked_hit,blocked_btb,blocked_target,span_hit,span_btb,span_target,fetch,warm,events,queued,head,peak,peak_ctx,nctx,alloc,stream,wpath,llc,trace_sha,exe_sha,bp_sha,block_sha,roi_sha'
    if a.compact:fields+=',weak_t,check,peak_short,pending_short,short_total,short_match,short_new,short_busy,short_avoid'
    with (D/(a.tag+'.csv')).open('w') as report,ThreadPoolExecutor(a.jobs)as pool:
        print(fields,file=report)
        for name in a.cases:
            path,digest=trace(a,name)
            results=list(pool.map(lambda k:run_one(a,name,path,digest,k,out),a.modes))
            assert all(len(fields.split(','))==len(r)for r in results)
            for k in ['stream','trace_sha','roi','hits','missed_t','hidden','forced']+([]if a.fast else ['warm','wpath']):
                assert len({r[fields.split(',').index(k)]for r in results})==1,k
            for line in results:print(*line,sep=',',file=report,flush=True)
if __name__=='__main__':main()
