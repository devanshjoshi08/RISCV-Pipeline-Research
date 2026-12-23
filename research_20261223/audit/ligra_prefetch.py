"""Two fixed Ligra demand sites, no injection and two value-oracle arms."""
from ligra_test import *
import struct,statistics,json
A,B=0x55555555c4e6,0x55555555c4ed
def prepare(t):
    src=CH/'ip/ooo_cpu.cc';assert sha(src)=='d78aad31d1a1629b8f0cb47d7e669d5b28aed070f31efa41189759993aafc120'
    s=src.read_text();k='#include "util/span.h"';s=subst(s,k,k+'\n#include "ligra_prefetch.h"')
    k='  return L1D_bus.issue_read(data_packet);'
    s=subst(s,k,'''  bool ok=L1D_bus.issue_read(data_packet);
  if(ok&&!warmup)indexed::state().begin(lq_entry.instr_id,lq_entry.ip.to<uint64_t>(),lq_entry.virtual_address.to<uint64_t>(),sim_cycle());
  return ok;''')
    k='        lq_entry->finish(std::begin(ROB), std::end(ROB));'
    s=subst(s,k,'''        if(!warmup)indexed::state().end(lq_entry->instr_id,lq_entry->ip.to<uint64_t>(),lq_entry->virtual_address.to<uint64_t>(),sim_cycle());
'''+k)
    k='  return store_bw.amount_consumed() + load_bw.amount_consumed();'
    s=subst(s,k,'''  if(!warmup){
    auto& g=indexed::state();
    if(!g.fifo.empty()&&g.fifo.front().ready<=sim_cycle()){
      auto req=g.fifo.front();g.fifo.pop();
      CacheBus::request_type p;
      p.v_address=p.address=champsim::address{req.addr};p.instr_id=req.id;p.ip=champsim::address{indexed::B};
      p.cpu=cpu;p.type=access_type::PREFETCH;p.is_translated=false;p.response_requested=false;
      if(L1D_bus.lower_level->add_pq(p))g.sent++;else g.rejected++;
    }
  }
'''+k)
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++');cpu=t/'cpu.cc';cpu.write_text(s)
    obj=t/'cpu.o';exe=t/'probe'
    subprocess.run([cxx,'-std=c++17','-O3','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+home+'/include','-I'+str(HERE),'-c',cpu,'-o',obj],cwd=D,check=True)
    objects=[p for p in sorted(OBJ.glob('*.cc.o'))if p.name not in ('src_ooo_cpu.cc.o','src_generated_environment.cc.o')]
    assert len(objects)==37
    subprocess.run([cxx,*objects,obj,CH/'monitor/generated_environment.o',OBJ/(CFG+'.o'),'-L'+home+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=D,check=True)
    subprocess.run([cxx,'-std=c++20','-O3',ROOT/'correction/map.cc','-o',t/'mapper'],check=True)
    return exe
def data(t):
    raw=(t/'raw.trace').read_bytes();seen=set();h=[];prod=None
    for n,z in enumerate(struct.iter_unpack('<Q8B6Q',raw)):
        if z[0]==A:prod=(n,z[11]);assert z[11]%4==0
        if z[0]==B:
            assert prod[0]==n-2
            x=prod[1];assert x not in seen;seen.add(x)
            h.append(struct.pack('<QQ',x,z[11]))
    (t/'indexed').write_bytes(b''.join(h))
def one(exe,t,mode,arm):
    env=dict(os.environ,PAIR_LOG=str(t/'events'),PF_ARM=str(arm))
    for k in ('PAIR_EARLY','PAIR_PRF'):env.pop(k,None)
    result=subprocess.run([exe,'-w','150000','-i','850000','--hide-heartbeat','--json',t/'out.json',t/(mode+'.trace')],cwd=t,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError(result.returncode,result.stdout[-1500:])
    n,cycles=map(int,re.search(r'Simulation complete CPU 0 instructions: (\d+) cycles: (\d+)',result.stdout).groups())
    q=list(map(int,next(line for line in result.stdout.splitlines()if line.startswith('PFGATE ')).split()[1:]))
    roi=json.loads((t/'out.json').read_text())[0]['roi']
    llc=roi['LLC']['LOAD']['miss'][0]
    if not arm:
        ref=next(x for x in csv.DictReader((ROOT/'correction/ip_ligra_timing_detail.csv').open())if x['early']=='0' and x['config']==CFG and x['mode']==mode)
        assert (n,cycles,sha(t/'events'))==(int(ref['instructions']),int(ref['cycles']),ref['events_sha'])
    rs=struct.iter_unpack('<5Q',(t/'timings').read_bytes())
    rows={a:(b,v,p,r) for a,b,v,p,r in rs if 150189<=a<1000000}
    pairs={i:(v,p,r,*rows[i+2][1:])for i,(b,v,p,r)in rows.items()if b==A and i+2 in rows and rows[i+2][0]==B}
    assert len(pairs)==68077,len(pairs)
    # Earliest data availability from a returned demand line. One request per cycle.
    first={}
    for a,p,r,b,u,v in pairs.values():first[a>>6]=min(r,first.get(a>>6,r))
    direct=[];line=[];avail=0
    for a,p,r,b,u,v in sorted(pairs.values(),key=lambda x:(first[x[0]>>6],x[0])):
        direct.append((u-(r+2),v-u));avail=max(avail+1,first[a>>6]+2)
        line.append((u-avail,v-u))
    def assess(items):
        return [sum(w>=d for w,l in items)for d in (1,16,64)]+[sum(max(0,min(l,w))for w,l in items),statistics.median(w for w,l in items),sum(l>100 for w,l in items)]
    cols=[mode,arm,n,cycles,llc,*q[1:],len(pairs),len(first),*assess(direct),*assess(line)]
    print(*cols,sep=',',flush=True)
    return [x[-3]>.05*cycles for x in [assess(direct),assess(line)]]
def main():
    assert sha(HERE/'LIGRA_PREFETCH.md')==(HERE/'ligra_prefetch.sha256').read_text().split()[0]
    print('case,arm,instructions,cycles,llc_load_miss,sent,rejected,dropped,absent,maxqueued,pairs,lines,now1,now16,now64,now_overlap,now_median,now_slow,line1,line16,line64,line_overlap,line_median,line_slow',flush=True)
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);exe=prepare(t);source(t);data(t)
        allowed={m:one(exe,t,m,0)for m in ('raw','byte')}
        for arm in (1,2):
            if any(x[arm-1]for x in allowed.values()):
                for m in allowed:one(exe,t,m,arm)
if __name__=='__main__':main()
