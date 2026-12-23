"""Replay the named trace sets under the two DPC4 full-bandwidth configurations."""
from build import root,work,sha,names
from guard import out
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv,json,subprocess,lzma,gzip,os,sys,hashlib,argparse,re
D=Path(__file__).resolve().parent
which=['GMS-gms.triangle_count.soc','627.cam4_s-573B','602.gcc_s-734B','605.mcf_s-472B','657.xz_s-56B','644.nab_s-5853B','600.perlbench_s-210B','GAP-bfs']
models=['raw','identity','full','last','byte']
def getinputs():
    home=root/'scratch/traces'
    for r in csv.DictReader((root/'inputs/Graph_prefix.csv').open()):
        yield r['name'],home/'Graph'/r['path'],r['sha256']
    for r in csv.DictReader((root/'inputs/spec17_prefix.csv').open()):
        yield r['file'].split('.champsimtrace')[0],home/'spec17'/r['subset']/(r['program']+'.xz'),r['sha256']
def compile_mapper():
    tool=work/'remap_records'
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-O3','-Wall','-Wextra',D/'map.cc','-o',tool],check=True)
    table={int(r['id']):(int(r['parent']),int(r['read_mask']),int(r['write_mask']))for r in csv.DictReader((root/'interactions/aliases/gpr.csv').open())}
    entries={}
    for s in subprocess.check_output([tool],text=True).splitlines():
        i,p,w,b=map(int,s.split(','));r=((1<<w)-1)<<b
        entries[i]=(p,r,255 if w>=4 else r)
    assert entries==table
    return tool
def extract(tool,case,p,h,workdir,skip,n):
    assert sha(p)==h
    opener=gzip.open if '.gz'in p.name else lzma.open
    with opener(p,'rb')as f:
        if skip:assert len(f.read(skip*64))==skip*64
        data=f.read(n*64);assert len(data)==n*64,(p,len(data),n)
    workdir.mkdir(exist_ok=True,parents=True)
    lines=subprocess.check_output([tool,workdir,','+','.join(models)+','],input=data).decode().splitlines()
    assert len(lines)==len(models)
    assert hashlib.sha256(data).hexdigest()==sha(workdir/'raw.trace')
    return lines
def run():
    global models
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--warmup',type=int,default=150000);q.add_argument('--roi',type=int,default=850000)
    q.add_argument('--skip',type=int,default=0);q.add_argument('--jobs',type=int,default=2)
    q.add_argument('--tag',default='pilot');q.add_argument('--cases',nargs='+',default=which)
    q.add_argument('--keep',action='store_true')
    q.add_argument('--only-byte',action='store_true',help='reuse mapper, test paired raw and source-only byte-aware inputs')
    a=q.parse_args()
    if a.only_byte:models=['raw','byte']
    pool={n:(p,h)for n,p,h in getinputs()};assert all(n in pool for n in a.cases),[n for n in a.cases if n not in pool]
    tool=compile_mapper()
    base=work/'runs'/a.tag;base.mkdir(exist_ok=True,parents=True)
    with (D/(a.tag+'_map.csv')).open('w')as mfile,(D/(a.tag+'_timing.csv')).open('w')as result, ThreadPoolExecutor(a.jobs)as jobs:
        print('case,skip,source,trace,mode,count,sources,destinations,renamed_sources,changed_src_records,split_reads,overflow,spaliases,sameparent_dests,seen,written',file=mfile)
        print('case,config,mode,equal_input,warmup,roi,instructions,cycles,misses,conditional,robmiss,l1loadmiss,l2loadmiss,llcloadmiss,l1prefetch,l2prefetch,l1useful,l2useful,memreads,memwrites,roi_sha',file=result)
        for case in a.cases:
            wd=base/case
            p,h=pool[case]
            r=extract(tool,case,p,h,wd,a.skip,a.warmup+a.roi+8192)
            digest={};first={}
            for s in r:
                k=s.split(',')[0];key=sha(wd/(k+'.trace'));digest[k]=key;first.setdefault(key,k)
                print(case,a.skip,h,key,s,sep=',',file=mfile,flush=True)
            def execute(job):
                cfg,k=job
                outname=wd/(cfg+'.'+k)
                stat=Path(str(outname)+'.json');log=Path(str(outname)+'.log')
                cmd=[out/cfg,'--hide-heartbeat','-w',str(a.warmup),'-i',str(a.roi),'--json',stat,wd/(k+'.trace')]
                with log.open('w')as f:subprocess.run(cmd,stdout=f,stderr=f,cwd=wd,check=True)
                assert 'Simulation complete CPU 0'in log.read_text()
                j=json.loads(stat.read_text())[0]['roi'];core=j['cores'][0]
                assert a.roi<=core['instructions']<=a.roi+8
                def cache(name,v):return j[name][v]
                dram=j['DRAM'][0]
                fields=[core['instructions'],core['cycles'],sum(core['mispredict'].values()),core['mispredict']['BRANCH_CONDITIONAL'],core['Avg ROB occupancy at mispredict']]
                fields.extend(cache(s,'LOAD')['miss'][0]for s in ['cpu0_L1D','cpu0_L2C','LLC'])
                fields.extend(cache(s,k1)for k1 in ['prefetch issued','useful prefetch']for s in ['cpu0_L1D','cpu0_L2C'])
                fields.extend(dram[q+' ROW_BUFFER_HIT']+dram[q+' ROW_BUFFER_MISS']for q in ['RQ','WQ'])
                fields.append(hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest())
                print(case,cfg,k,*fields[:4],flush=True)
                return (cfg,k),fields
            worklist=[(cfg,k)for cfg in names for k in first.values()]
            rows=dict(jobs.map(execute,worklist))
            for cfg in names:
                for k in models:
                    old=first[digest[k]];row=rows[cfg,old]
                    print(case,cfg,k,old,a.warmup,a.roi,*row,sep=',',file=result,flush=True)
                if 'identity' in digest and rows[cfg,'raw']!=rows[cfg,first[digest['identity']]]:print('IDENTITY DRIFT',case,cfg,flush=True)
            if not a.keep:
                for k in models:(wd/(k+'.trace')).unlink()
if __name__=='__main__':run()
