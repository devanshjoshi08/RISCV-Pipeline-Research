"""Hot hit probe. Never change channels, request contents or the local DPC4 checkout."""
import collections, csv, hashlib, os, re, struct, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent/'.work/hit'
ROOT = HERE.parents[1]/'scratch/champ'
D = ROOT/'dpc4'
B = ROOT/'build'
CFG = '1C.fullBW.nopref'
HITIP = 0x101000
BASE = 0x401000
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def put(s,k,new):
    assert s.count(k)==1,(k,s.count(k))
    return s.replace(k, new)

def obs(what,identifier,ip='0',ea='0'):
    def cast(x):
        return x+'.template to<uint64_t>()' if x!='0' else '0'
    return ('\n  if(!warmup) printf("EV '+what+' %llu %llu %llu %llu\\n", '+
            '(unsigned long long)('+identifier+'),(unsigned long long)(current_time.time_since_epoch()/clock_period), '+
            '(unsigned long long)('+cast(ip)+'), (unsigned long long)('+cast(ea)+'));')

def source():
    f=D/'src/ooo_cpu.cc'
    assert digest(f)=='4601846779f1336855036dce2ab90bb9aee5d17afbbc3a5d976ed8652520a25b'
    c=f.read_text()
    for k,mark in [('  instr.executed = true;','x'),('  instr.completed = true;','d')]:
        c=put(c,k,k+obs(mark,'instr.instr_id','instr.ip'))
    k='        lq_entry->fetch_issued = true;'
    c=put(c,k,k+obs('q','lq_entry->instr_id','lq_entry->ip','lq_entry->virtual_address'))
    k='    for (auto& lq_entry : LQ) {\n      if (lq_entry.has_value() && lq_entry->fetch_issued'
    c=put(c,k,obs('p','0',ea='l1d_it->v_address')+'\n'+k)
    k='        lq_entry->finish(std::begin(ROB), std::end(ROB));'
    c=put(c,k,'''        static const bool exact = std::getenv("HIT_EXACT")!=nullptr;
        static const auto first = exact ? std::strtoul(std::getenv("HIT_EXACT"),nullptr,10) : 0;
        if (!warmup && exact && lq_entry->instr_id>=first && lq_entry->virtual_address!=l1d_it->v_address) continue;'''+obs('r','lq_entry->instr_id','lq_entry->ip','l1d_it->v_address')+'\n'+k)
    f=D/'src/cache.cc'
    assert digest(f)=='ffb75da6ca78d6ed3eb204139e13dbc9f55282f8dbb55e39d276fc5df162be82'
    a=f.read_text()
    k='  return [time = current_time + (warmup ? champsim::chrono::clock::duration{} : HIT_LATENCY), ul]'
    a=put(a,k,k[:-1]+', this]')
    k='    retval.event_cycle = time;'
    a=put(a,k,k+'\n    if (NAME=="cpu0_L1D")'+obs('s','retval.instr_id','retval.ip','retval.v_address'))
    k='  const auto hit = (way != set_end);'
    a=put(a,k,k+'\n  if (NAME=="cpu0_L1D") { if (hit){'+obs('h','handle_pkt.instr_id','handle_pkt.ip','handle_pkt.v_address')+'} else {'+obs('m','handle_pkt.instr_id','handle_pkt.ip','handle_pkt.v_address')+'} }')
    return c,a

def build():
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=D,text=True).strip()=='6513c5c45212ca677a9f046a51f278a70b0360f0'
    home=os.environ.get('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.environ.get('CXX','c++')
    for k,s in zip(['ooo_cpu','cache'],source(),strict=True):
        f=WORK/(k+'.cc')
        f.write_text(s)
        subprocess.run([cxx,'-std=c++17','-O3','-Wno-deprecated-declarations','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+home+'/include','-c',f,'-o',f.with_suffix('.o')],cwd=D,check=True)
    objs=[p for p in sorted(B.glob('*.cc.o')) if p.name not in ('src_ooo_cpu.cc.o','src_cache.cc.o')]
    assert len(objs)==37
    subprocess.run([cxx,*objs,WORK/'ooo_cpu.o',WORK/'cache.o',B/(CFG+'.o'),'-L'+home+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',WORK/'probe'],cwd=D,check=True)

def trace(lag,offset):
    # Head r10 points to a hot eight-element circular linked list.
    # A consumes it with displacement offset. B chases the next head.
    # Each synthetic ALU between A and B copies the original pointer.
    # C copies B to r10 for the next iteration. A has no child.
    def inst(k,d,s=0,addr=0):
        b=int(d==26)
        return struct.pack('<Q8B6Q',HITIP+4*k,b,b,d,0,s,0,0,0,0,0,addr,0,0,0)
    stream=[]
    for node in range(8):
        addr=BASE+node*128
        stream.append(inst(0,11,10,addr+offset))
        for j in range(lag):stream.append(inst(1+j,12,12 if j else 10))
        stream.extend([inst(1+lag,13,12 if lag else 10,addr),inst(2+lag,10,13),inst(3+lag,26)])
    path=WORK/'pair.trace'
    path.write_bytes(b''.join(stream)*512)
    return path

def run(exe,path,lag,exact):
    env=os.environ.copy()
    env.pop('HIT_EXACT',None)
    if exact:env['HIT_EXACT']=str((lag+4)*352)
    args=[exe,'-w',str((lag+4)*256),'-i',str((lag+4)*512),'--hide-heartbeat',path]
    res=subprocess.run(args,cwd=WORK,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=8)
    if res.returncode:raise RuntimeError(res.returncode,res.stdout[-600:])
    n,cyc=map(int,re.search(r'Simulation complete CPU 0 instructions: (\d+) cycles: (\d+)',res.stdout).groups())
    return (n,cyc),res.stdout

def main():
    WORK.mkdir(parents=True,exist_ok=True)
    if not os.environ.get('SKIP_BUILD'):build()
    path=trace(2,32)
    for exe,mode in [(B/CFG,0),(WORK/'probe',0),(WORK/'probe',1)]:
        r,o=run(exe,path,2,mode)
        print(exe,mode,r)
        (WORK/(exe.name+str(mode)+'.log')).write_text(o)
if __name__=='__main__':main()
