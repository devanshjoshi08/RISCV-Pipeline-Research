"""Verify whether spurious page requests propagate to secondary caches on two workloads."""
from warm_gate import *
from zig_gate import berti
from warm_replay import decode
import warm_gate as g
CASES=['whiskey','sierra.a.3']
def src():
    x=patch_src()
    x['prefetcher_berti_berti']=berti('metered')
    p=PYTH/'pythia.cc';assert sha(p)=='3bc2592201db5a040126accd8e51c1f102d4ee5f6a4610c957e93378b06f8408'
    x['prefetcher_pythia_pythia']='#include "high_page.hh"\n'+subst(p.read_text(),'    intern_->prefetch_line(pf_addr, true, 0);','''    auto accepted=intern_->prefetch_line(pf_addr, true, 0);
    high::pages.generated(intern_->warmup,check::trial().c.va,pf_addr.to<uint64_t>(),accepted);''')
    s=x['src_cache'];k='  auto metadata_thru = handle_pkt.pf_metadata;'
    s=subst(s,k,'''  high::pages.lookup(NAME,warmup,handle_pkt.address.to<uint64_t>(),handle_pkt.v_address.to<uint64_t>(),handle_pkt.type==access_type::PREFETCH,hit,current_time.time_since_epoch()/clock_period);
'''+k)
    k='    // Allocate an MSHR'
    s=subst(s,k,'''    high::pages.forwarded(NAME,warmup,handle_pkt.address.to<uint64_t>(),handle_pkt.v_address.to<uint64_t>(),handle_pkt.type==access_type::PREFETCH);
'''+k)
    x['src_cache']='#include "high_page.hh"\n'+s
    return x
def prep(t,n):
    spec=next(r for r in csv.DictReader((ROOT/'timed/native.csv').open())if r['case']==n and r['id']=='9')
    ref=T/'native'/(n+'_20_9.bp')
    assert sha(T/(n+'.trace'))==spec['trace_sha'] and sha(ref)==spec['predict_sha']
    for rec in struct.iter_unpack('<Q8B6Q',(T/(n+'.trace')).read_bytes()):assert not any(v>>63 for v in rec[9:])
    with (t/'choice').open('wb')as f:
        for e in struct.iter_unpack('<Q4I8B',ref.read_bytes()):f.write(struct.pack('<QI4B',e[0],e[1],e[5],e[10],0,e[7]))
    return spec,ref
def one(t,exe,n,spec,ref,p):
    env=dict(os.environ,PAIR_LOG=str(t/'hit'),A_STOP='0',PF_POLICY=str(p))
    for k in ('PAIR_EARLY','PAIR_PRF'):env.pop(k,None)
    proc=subprocess.run([exe,'-w','500000','-i','1000000','--hide-heartbeat','--json',t/'j',T/(n+'.trace')],cwd=t,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if proc.returncode:raise RuntimeError(proc.returncode,proc.stdout[-1400:])
    fast,fc=map(int,re.search(r'Warmup complete CPU 0 instructions: (\d+) cycles: (\d+)',proc.stdout).groups())
    j=json.loads((t/'j').read_text())[0]['roi'];c=j['cores'][0]
    digest=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()
    pfns={int(line.split()[3],16)>>12 for line in proc.stdout.splitlines()if line.startswith("HITPFN ")}
    for line in proc.stdout.splitlines():
        if line.startswith("HITPFN "):print(n,p,line,file=sys.stderr,flush=True)
    metrics=list(map(int,next(v.split()[1:]for v in proc.stdout.splitlines() if v.startswith('WARMGATE '))))
    assert metrics[3:6]==[0,0,0]
    if p==5:
        assert j==json.loads(ref.with_suffix('.json').read_text())[0]['roi']
        assert sha(t/'hit')==spec['miss_sha'] and int(spec['cycles'])==c['cycles']
    events=decode((None,(t/'pf').read_bytes()))
    for line in (t/'page').read_text().splitlines():
        phase,pfn,*vals=map(int,line.split(','))
        selected=[e for e in events if e[7]==phase]
        odd=[e for e in selected if e[2]>>63]
        assert all((e[3]>>12)in pfns and e[6]==2 for e in odd)
        assert vals[3]==len(odd)
        totals=[0]*8
        for row in csv.reader((t/'zig').open()):
            if int(row[0])==phase:
                for k,v in enumerate(row[2:10]):totals[k]+=int(v)
        print(n,p,phase,fast,fc,c['instructions'],c['cycles'],metrics[1],metrics[2],metrics[6],*totals,len(selected),len(odd),sum(e[9] for e in odd),pfn,len(pfns),*vals,digest,sha(t/'hit'),sha(t/'pf'),sep=',',flush=True)
def main():
    assert sha(HERE/'ZIG_TRANSFER.md')==(HERE/'zig_transfer.sha256').read_text().split()[0]
    print('name,policy,warm,warm_ret,warm_cycles,inst,cycles,issued,fast,fallback,tests,bad,negative,aliased_undemanded,bursts,bad_bursts,bad_xpage,bad_hi,decisions,pythia_hi,explore_hi,pfn,n_pfn,l1d_look,l1d_hit,l1d_fwd,l2_look,l2_hit,l2_fwd,l2self_look,l2self_hit,l2self_fwd,child_try,child_sent,child_cross,llc_look,llc_hit,llc_fwd,llc_child,llc_child_fwd,nonpf,roi,events,pf',flush=True)
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);g.patch_src=src;exe=build(t)
        for n in CASES:
            spec,ref=prep(t,n)
            for p in [5,6]:one(t,exe,n,spec,ref,p)
if __name__=='__main__':main()
