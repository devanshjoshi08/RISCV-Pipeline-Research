"""Independent physical register accounting on the DPC4 core. Outputs inside audit only."""
import argparse,csv,hashlib,os,re,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
CH=HERE.parent/'scratch/champ'
D=CH/'dpc4';OBJ=CH/'build'
FIELDS='warm hot warmlast first renamed touched destnames srcfirst extra maximum minfree scans probes large maxid cycles large_cycles definite possible blocked would_delay duplicates allnames extras sp_removed actual_src actual_dest'.split()
def subst(s,k,v):
    if s.count(k)!=1:raise Exception(k,s.count(k))
    return s.replace(k,v)
def patch():
    s=(D/'src/ooo_cpu.cc').read_text()
    k='#include "util/span.h"'
    s=subst(s,k,k+'\n#include "reg_meter.h"\nusing regmeter::meter;')
    k='    roi_stats = sim_stats;'
    s=subst(s,k,k+'\n    if (!warmup) meter.done();')
    k='    arch_instr.source_registers.clear();'
    s=subst(s,k,'''    meter.warm++;meter.warmlast=arch_instr.instr_id;
'''+k)
    k='  ::do_stack_pointer_folding(arch_instr);'
    s=subst(s,k,'''  if(!warmup){
    if(!meter.hot)meter.first=arch_instr.instr_id;
    meter.hot++;meter.sp_removed+=arch_instr.destination_registers.size();
  }
  ::do_stack_pointer_folding(arch_instr);
  if(!warmup)meter.sp_removed-=arch_instr.destination_registers.size();''')
    k='  champsim::bandwidth search_bw{SCHEDULER_SIZE};'
    s=subst(s,k,k+'''
  if(!warmup){meter.step();meter.allnames+=meter.touched;meter.extras+=meter.extra;}''')
    start=s.index('    // if there aren\'t enough physical registers available for the next instruction')
    end=s.index('    if (!rob_it->executed)',start)
    s=s[:start]+'''    if (rob_it->scheduled) {
      if(!warmup)meter.visit(*rob_it,reg_allocator.count_free_registers());
    } else {
      unsigned needed=rob_it->destination_registers.size();
      for(auto a=rob_it->source_registers.begin();a!=rob_it->source_registers.end();++a){
        if(*a<=0||*a>=256||meter.frontend[*a]!=reg_allocator.isAllocated(*a))std::abort();
        if(!meter.frontend[*a]){
            needed++;
            meter.duplicates+=std::find(rob_it->source_registers.begin(),a,*a)!=a;
        }
      }
      if (reg_allocator.count_free_registers() < needed) {meter.blocked++;break;}
      if (rob_it->ready_time <= current_time) {
        if(!warmup&&meter.had_break&&!meter.stalled){meter.would_delay++;meter.stalled=true;}
        do_scheduling(*rob_it);
        ++progress;
      }
    }

'''+s[end:]
    k='    src_reg = reg_allocator.rename_src_register(src_reg);'
    s=subst(s,k,'    meter.source(src_reg);\n'+k)
    k='    dreg = reg_allocator.rename_dest_register(dreg, instr.instr_id);'
    s=subst(s,k,'    auto original=dreg;\n'+k+'\n    meter.dest(original,dreg);')
    k='  instr.scheduled = true;'
    s=subst(s,k,k+'\n  meter.renamed++;meter.account(reg_allocator.count_free_registers());')
    k='      reg_allocator.retire_dest_register(dreg);'
    s=subst(s,k,'      meter.retire(dreg);\n'+k+'\n      meter.account(reg_allocator.count_free_registers());')
    return s
def build(t,config,custom=None):
    rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=D,text=True).strip()
    assert rev=='6513c5c45212ca677a9f046a51f278a70b0360f0',rev
    src=t/'meter.cc';src.write_text(patch()if not custom else custom(t,patch()))
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    cxx=os.getenv('CXX','c++')
    obj=t/'meter.o';exe=t/'meter'
    subprocess.run([cxx,'-std=c++17','-O3','-Iinc','-I.csconfig','-I../CLI11-2.5.0/include','-I..','-I'+home+'/include','-I'+str(HERE),'-c',src,'-o',obj],cwd=D,check=True)
    objects=[p for p in sorted(OBJ.glob('*.cc.o'))if p.name!='src_ooo_cpu.cc.o']
    assert objects
    subprocess.run([cxx,*objects,obj,OBJ/(config+'.o'),'-L'+home+'/lib','-llzma','-lz','-lbz2','-lfmt','-o',exe],cwd=D,check=True)
    return exe
def run(exe,path,extra=()):
    body=subprocess.check_output([exe,'-w','150000','-i','850000','--hide-heartbeat',path],cwd=exe.parent,text=True,stderr=subprocess.STDOUT)
    r=next(dict(zip(FIELDS+list(extra),map(int,line.split()[1:]),strict=True))for line in body.splitlines() if line.startswith('REGMETER '))
    for key,name in (('warmup','Warmup'),('roi','Simulation')):
        n,cycles=map(int,re.search(name+r' complete CPU 0 instructions: (\d+) cycles: (\d+)',body).groups())
        r[key+'_instructions']=n;r[key+'_cycles']=cycles
    assert r['first']==r['warmlast']+1 and r['warm']>=r['warmup_instructions'] and r['touched']>=r['destnames']
    assert r['roi_instructions']>=850000 and r['cycles']==r['roi_cycles']
    assert 0<=r['would_delay']<=r['definite']<=r['possible']<=r['cycles']
    r['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',default='triangle');p.add_argument('--config',default='1C.fullBW.nopref')
    p.add_argument('--modes',default='raw,full,last,byte,identity')
    a=p.parse_args();folder=(CH/a.data).resolve()
    assert hashlib.sha256((HERE/'REG_PROTOCOL.md').read_bytes()).hexdigest()==(HERE/'reg_protocol.sha256').read_text().split()[0]
    w=csv.DictWriter(sys.stdout,fieldnames=['subject','config','mode']+FIELDS+'warmup_instructions warmup_cycles roi_instructions roi_cycles sha256'.split(),lineterminator='\n');w.writeheader()
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        exe=build(Path(t),a.config)
        for mode in a.modes.split(','):
            path=folder/(mode+'.trace')
            print(path,file=sys.stderr,flush=True)
            row=run(exe,path)
            if mode=='raw':base=row
            if mode=='identity':
                assert all(base[k]==row[k]for k in ('warm','hot','first','minfree','touched','roi_cycles','roi_instructions','large','probes'))
            w.writerow(dict(row,subject=folder.name,config=a.config,mode=mode));sys.stdout.flush()
if __name__=='__main__':main()
