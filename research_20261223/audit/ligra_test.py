"""Check whether the early-release ledger includes dispatch backpressure."""
from reg_audit import *
import lzma
CASE='Ligra-ligra_Triangle.com'
CFG='1C.fullBW.nopref'
ROOT=HERE.parent
META='warm hot common_misses common_branches miss_hash branch_hash first total dib completed lookup promotion latency ready_queue all_full rob_full lq_head sq_head misc_full prf_full early_full ready_full early_rob ready_rob early_lq ready_lq early_sq ready_sq'.split()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def staged(t):
    src=CH/'ip/ooo_cpu.cc';assert sha(src)=='d78aad31d1a1629b8f0cb47d7e669d5b28aed070f31efa41189759993aafc120'
    s=src.read_text()
    k='#include "util/span.h"'
    s=subst(s,k,k+'\n#include "ligra_meter.h"')
    k='    roi_stats = sim_stats;'
    s=subst(s,k,k+'\n    if(!warmup)lag::stats.show();')
    k='  sim_stats.total_branch_types.increment(arch_instr.branch);'
    s=subst(s,k,k+'\n  lag::stats.intro(arch_instr.instr_id,arch_instr.is_branch,warmup);')
    k='      if (!warmup) {\n        fetch_resume_time = champsim::chrono::clock::time_point::max();'
    s=subst(s,k,'''      if(!warmup)lag::stats.miss(arch_instr.instr_id);
      if(!warmup && lag::stats.oracle && arch_instr.branch==BRANCH_CONDITIONAL){
          stop_fetch=arch_instr.branch_taken;
      }else if(!warmup){
        if(arch_instr.branch==BRANCH_CONDITIONAL)lag::stats.observe(arch_instr.instr_id,sim_cycle());
        fetch_resume_time = champsim::chrono::clock::time_point::max();''')
    k='  if (dib_result) {'
    s=subst(s,k,k+'\n    lag::stats.lookup(instr.instr_id,sim_cycle());')
    k='  auto mark_for_dib = [time = current_time, lat = DIB_HIT_LATENCY, warmup = warmup](auto& x) {'
    s=subst(s,k,k.replace('[time','[this,time')+'\n    lag::stats.promote(x.instr_id,sim_cycle(),lat/clock_period);')
    k='long O3_CPU::decode_instruction()\n{'
    s=subst(s,k,k+'''
  if(!warmup&&std::size(DISPATCH_BUFFER)==DISPATCH_BUFFER_SIZE){
    const auto &m=DISPATCH_BUFFER.front();
    int cause=0;
    if(std::size(ROB)==ROB_SIZE)cause=1;
    else if(!m.source_memory.empty()&&std::size_t(std::count_if(std::begin(LQ),std::end(LQ),[](const auto&e){return !e;}))<m.source_memory.size())cause=2;
    else if(m.destination_memory.size()+SQ.size()>SQ_SIZE)cause=3;
    lag::stats.blocked(sim_cycle(),cause);
  }''')
    for obj,dib in [('db_entry','false'),('dib_entry','true')]:
        k='paired::ledger.decode('+obj+',sim_cycle());'
        s=subst(s,k,k+'\n      if ('+obj+'.branch==BRANCH_CONDITIONAL)lag::stats.discharge('+obj+'.instr_id,sim_cycle(),'+dib+');')
    k='      if (reg_allocator.count_free_registers() < (sources_to_allocate + rob_it->destination_registers.size())) {'
    s=subst(s,k,k+'\n        lag::stats.curr=sim_cycle();')
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++');cpu=t/'cpu.cc';cpu.write_text(s)
    obj=t/'cpu.o';exe=t/'probe'
    subprocess.run([cxx,'-std=c++17','-O3','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+home+'/include','-I'+str(HERE),'-c',cpu,'-o',obj],cwd=D,check=True)
    objects=[p for p in sorted(OBJ.glob('*.cc.o'))if p.name not in ('src_ooo_cpu.cc.o','src_generated_environment.cc.o')]
    assert len(objects)==37
    subprocess.run([cxx,*objects,obj,CH/'monitor/generated_environment.o',OBJ/(CFG+'.o'),'-L'+home+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=D,check=True)
    subprocess.run([cxx,'-std=c++20','-O3',ROOT/'correction/map.cc','-o',t/'mapper'],check=True)
    return exe
def source(t):
    r=next(x for x in csv.DictReader((ROOT/'inputs/Graph_prefix.csv').open())if x['name']==CASE)
    path=ROOT/'scratch/traces/Graph'/r['path'];assert sha(path)==r['sha256']
    with lzma.open(path,'rb')as f:raw=f.read(64*1008192)
    assert len(raw)==64*1008192
    subprocess.run([t/'mapper',t,',byte,'],input=raw,stdout=subprocess.DEVNULL,check=True)
    (t/'raw.trace').write_bytes(raw)
    for row in csv.DictReader((ROOT/'correction/graph_map.csv').open()):
        if row['case']==CASE:assert row['trace']==sha(t/(row['mode']+'.trace'))
def hybrid(t,mask):
    x=(t/'raw.trace').read_bytes();y=(t/'byte.trace').read_bytes();z=bytearray(x);cnt=0
    for i in range(0,len(z),64):
        if x[i+12:i+16]==y[i+12:i+16]:continue
        if (x[i+32:i+40]!=bytes(8))==(mask=='load'):
            z[i+12:i+16]=y[i+12:i+16];cnt+=1
    print(mask,'modified records',cnt,file=sys.stderr,flush=True)
    (t/'hybrid.trace').write_bytes(z);return t/'hybrid.trace'
def run_one(exe,t,path,mode,instant):
    env=dict(os.environ,PAIR_EARLY='1',PAIR_LOG=str(t/'events'))
    for k in ('PAIR_PRF','LAG_INSTANT'):env.pop(k,None)
    if instant:env['LAG_INSTANT']='1'
    result=subprocess.run([exe,'-w','150000','-i','850000','--hide-heartbeat',path],cwd=t,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError(result.returncode,result.stdout[-1500:])
    body=result.stdout
    vals=next(dict(zip(META,map(int,line.split()[1:]),strict=True))for line in body.splitlines() if line.startswith('LAGTEST '))
    n,cycles=map(int,re.search(r'Simulation complete CPU 0 instructions: (\d+) cycles: (\d+)',body).groups())
    assert vals['all_full']==sum(vals[k]for k in ('rob_full','lq_head','sq_head','misc_full'))
    assert vals['dib']==vals['completed'] and vals['total']==sum(vals[k] for k in ('lookup','promotion','latency','ready_queue'))
    if not instant:
        ref=next(x for x in csv.DictReader((ROOT/'correction/ip_ligra_timing_detail.csv').open()) if x['early']=='1'and x['config']==CFG and x['mode']==mode)
        assert int(ref['cycles'])==cycles and int(ref['instructions'])==n and ref['events_sha']==sha(t/'events')
        assert int(ref['conditional_blocked'])==vals['total']
    return dict(vals,mode=mode,instant=int(instant),instructions=n,cycles=cycles,trace_hash=sha(path),events=sha(t/'events'))
def main():
    assert sha(HERE/'LIGRA_PROTOCOL.md')==(HERE/'ligra_protocol.sha256').read_text().split()[0]
    out=csv.DictWriter(sys.stdout,fieldnames=['mode','instant','instructions','cycles']+META+['trace_hash','events'],lineterminator='\n');out.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE)as d:
        t=Path(d);exe=staged(t);source(t)
        reference=None;cycles={}
        for inst in (False,True):
            for mode in ('raw','byte','load','others'):
                if mode in ('load','others') and (not inst or cycles['byte']<=1.05*cycles['raw']):continue
                path=t/(mode+'.trace')if mode in ('raw','byte') else hybrid(t,mode)
                result=run_one(exe,t,path,mode,inst)
                if not reference:reference=result
                assert all(reference[k]==result[k]for k in ('first','common_misses','common_branches','miss_hash','branch_hash'))
                cycles[mode]=result['cycles'];out.writerow(result);sys.stdout.flush()
                print(mode,inst,cycles[mode],file=sys.stderr,flush=True)
if __name__=='__main__':main()
