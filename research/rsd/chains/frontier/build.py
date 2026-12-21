"""Instrument a clean, pinned CBP build without changing the native branch predictor."""
import subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
source,work=map(lambda s:Path(s).resolve(),sys.argv[1:3])
extra=sys.argv[3:]
assert extra in ([],['strict'])
work.mkdir()
with subprocess.Popen(['git','-C',source,'archive','607496629452740887dc1b90a46834cc90dda1e0'],stdout=subprocess.PIPE) as p:
    subprocess.run(['tar','xf','-'],cwd=work,stdin=p.stdout,check=True)
    assert p.wait()==0
file=work/'lib/uarchsim.cc'
s=file.read_text()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a))
    s=s.replace(a,b)
if extra:
    for reg in 'BC':
        loc=f'if(inst->A.log_reg != RFZERO)\n      {{\n          exec_cycle = MAX(exec_cycle, RF[inst->{reg}.log_reg]);'
        sub(loc,loc.replace('A.log_reg',reg+'.log_reg'),2)
sub('   if (inst->is_load || inst->is_store) {\n      if (ldst_lanes)',r"""   const uint64_t observed_ready=exec_cycle;
   if (inst->is_load || inst->is_store) {
      if (ldst_lanes)""")
sub('   const uint64_t agen_cycle = is_mem(inst->insn_class)',r"""   const uint64_t observed_issue=exec_cycle;
   const uint64_t agen_cycle = is_mem(inst->insn_class)""")
sub('   if(is_branch)\n   {\n       bool predicted_taken = false;',r"""   {
#ifdef NDEBUG
#error Keep assertions enabled
#endif
       static FILE *file=fopen("timing.bin","wb");
       auto reg=[](auto &operand)->uint64_t{return operand.valid?operand.log_reg:255;};
       uint64_t fields=reg(inst->A)|(reg(inst->B)<<8)|(reg(inst->C)<<16)|(reg(inst->D)<<24)
                      |(uint64_t(inst->insn_class)<<32)|(uint64_t(piece)<<40)
                      |(uint64_t(inst->is_last_piece)<<48)|(uint64_t(inst->is_load)<<49)
                      |(uint64_t(inst->is_store)<<50)|(uint64_t(br_mispred)<<51)
                      |(uint64_t(is_cond_br(inst->insn_class)&&_current_execute_info.taken.value())<<52);
       const uint64_t mem=(inst->is_load||inst->is_store)?inst->addr:0;
       uint64_t length=(inst->is_load||inst->is_store)?inst->size:0;
       assert(length<256 && exec_cycle<=UINT32_MAX && fetch_cycle<=UINT32_MAX);
       uint64_t row[]={inst->pc,fields|(length<<56),mem,inst->D.valid?inst->D.value:0,
                       (predict_cycle<<32)|exec_cycle,(observed_ready<<32)|observed_issue,
                       br_mispred?(fetch_cycle-predict_cycle):0};
       size_t ok=file?fwrite(row,sizeof(row),1,file):0;
       assert(ok==1);
   }
   if(is_branch)
   {
       bool predicted_taken = false;""")
file.write_text(s)
with (work/'build.log').open('wb') as f:
    subprocess.run(['make','-C','lib','-j2'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
    subprocess.run(['c++','-std=c++17','-O3','cond_branch_predictor_interface.cc','lib/libcbp.a','-lz','-o','test'],cwd=work,stdout=f,stderr=subprocess.STDOUT,check=True)
