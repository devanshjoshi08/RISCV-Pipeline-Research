"""Propagate the SPEC-only constraints into paired graph timing. Reuse equal digests."""
from transfer import S,D,R,sha,inputs,subprocess,lzma,gzip,hashlib,csv,tools
import json
W=S/'measure'
def execute(exe,tag,b):
    s=W/(tag+'.json');t=W/(tag+'.log')
    with t.open('w')as o:subprocess.run([exe,'--hide-heartbeat','-w','150000','-i','850000','--json',s,b],cwd=W,check=True,stdout=o,stderr=o)
    assert 'Simulation complete CPU 0'in t.read_text()
    obj=json.loads(s.read_text())[0]['roi'];c=obj['cores'][0]
    assert 850000<=c['instructions']<=850008
    return c['instructions'],c['cycles'],hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def main():
    tools()
    W.mkdir(exist_ok=True,parents=True)
    no=R/'scratch/champ/guard/1C.fullBW.nopref';pf=R/'scratch/valid/bound/guard'
    binaries=(sha(no),sha(pf))
    known={(r['case'],r['mode']):r for r in csv.DictReader((R/'valid/graphs.csv').open())}
    samples=list(csv.DictReader((D/'transfer.csv').open()))
    assert len(samples)==46
    table={}
    # Times reported as speedups relative to the equally remapped no-prefetch arm.
    with (D/'timing.csv').open('w')as out:
        print('name,mode,trace_sha,source,no_i,no_c,no_roi,pf_i,pf_c,pf_roi,gain,no_exe,pf_exe',file=out)
        for g,name,p,h in inputs():
            if g!='graph'or(name,'raw')not in known:continue
            assert sha(p)==h
            buf=None
            def report(mode,digest):
                src,ni,nc,nh,pi,pc,ph=table[digest]
                gain=100*(int(pi)*int(nc)/(int(pc)*int(ni))-1)
                print(name,mode,digest,src,ni,nc,nh,pi,pc,ph,gain,*binaries,sep=',',file=out,flush=True)
                print(name,mode,src,round(gain,4),flush=True)
            for mode in ('raw','byte'):
                r=known[name,mode];assert binaries[1]==r['exe_sha']
                line=(name+'@'+mode,r['reference_instructions'],r['reference_cycles'],r['reference_sha'],r['instructions'],r['cycles'],r['roi_sha'])
                digest=r['trace_sha']
                if digest in table:assert table[digest][1:]==line[1:]
                table[digest]=line
                report(mode,digest)
            for a in samples:
                if a['name']!=name:continue
                mode=a['method'];digest=a['remap_sha']
                if digest not in table:
                    if buf is None:
                        with (lzma.open if '.xz'in p.suffix else gzip.open)(p,'rb')as src:buf=src.read(1008192*64)
                    assert hashlib.sha256(buf).hexdigest()==a['raw_sha']
                    subprocess.check_output([S/mode,W,',byte,'],input=buf)
                    b=W/'byte.trace';assert sha(b)==digest
                    tag=name+'@'+mode
                    table[digest]=(tag,*execute(no,tag+'-no',b),*execute(pf,tag+'-pf',b))
                    b.unlink()
                report(mode,digest)
if __name__=='__main__':main()
