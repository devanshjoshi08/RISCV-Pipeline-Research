"""Gate simultaneous source capture by a set selected entirely from training."""
import csv,sys,hashlib
from pathlib import Path
from cbp_probe import replace_one as sub

def write_set(csv_path,name,output):
    counts={64:0,128:0,256:0}
    with output.open('w') as f:
        for row in csv.DictReader(csv_path.open()):
            if row['name']!=name:continue
            # PC and the two subgroup indicators are products of training only.
            # The ROI count is used exclusively for checking replay integrity.
            mode=64 | (128 if row['candidates']=='1' else 0) | (256 if row['strict']=='1' else 0)
            print(row['pc'],mode,file=f)
            for flag in counts:
                if mode&flag:counts[flag]+=int(row['roi'])
    return counts

def apply(dest):
    h=dest/'lib/uarchsim.cc';s=h.read_text()
    s=sub(s,'namespace multi {','''#include <unordered_map>
namespace multi {
static bool selected(uint64_t pc,uint64_t mode){
   const auto gate=mode&(64|128|256);
   if(!gate)return true;
   static const auto pcs=[](){
       std::unordered_map<uint64_t,unsigned>table;
       FILE*fp=fopen("sites.list","r");assert(fp);
       unsigned long long pc;unsigned gate;
       while(fscanf(fp,"%llx %u",&pc,&gate)==2){assert(!table.count(pc));table[pc]=gate;}
       assert(feof(fp));assert(fclose(fp)==0);return table;
   }();
   const auto it=pcs.find(pc);
   return it!=pcs.end() && (it->second & gate)==gate;
}''')
    s=sub(s,'   const bool target=(gpr&&(mode&1)) || (simd&&(mode&2));','''   const bool permit=multi::selected(inst->pc,mode);
   const bool target=permit && ((gpr&&(mode&1)) || (simd&&(mode&2)));''')
    s=sub(s,'previous>RF[d] && (mode&4)','previous>RF[d] && (mode&4) && permit')
    h.write_text(s)
