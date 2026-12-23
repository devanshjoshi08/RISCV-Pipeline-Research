#pragma once
#include <array>
#include <cstdio>
#include <cstdlib>
namespace regnorm {
using U=uint64_t;
struct Balance {
 std::array<uint8_t,1008192> goal{};
 bool normalize=false;
 U peak=0,maxdebt=0,debt=0,total=0,extra_stalls=0,allpeak=0,fee=0;
 U misses=0,tail=0,branches=0,tracehash=0,misshash=0,last=0,renamed_last=0;
 Balance(){
    auto key=std::getenv("REG_PLAN");
    if(key&&*key){
       FILE*f=std::fopen(key,"rb");
       if(!f||std::fread(goal.data(),1,goal.size(),f)!=goal.size()||std::fgetc(f)!=EOF||std::fclose(f))std::abort();
       normalize=true;
    }
 }
 unsigned extra(const ooo_model_instr&i){
    if(i.instr_id!=meter.renamed||i.instr_id>=goal.size())std::abort();
    if(!normalize)return 0;
    unsigned fresh[8]{},n=0;
    auto add=[&](unsigned x){
       if(!x||x>255)std::abort();
       if(!meter.frontend[x]&&std::find(fresh,fresh+n,x)==fresh+n)fresh[n++]=x;
    };
    for(auto x:i.source_registers)add(x);
    for(auto x:i.destination_registers)add(x);
    if(meter.touched+n>goal[i.instr_id])std::abort();
    return unsigned(goal[i.instr_id]-meter.touched-n);
 }
 void account(const ooo_model_instr&i){
    renamed_last=i.instr_id;
    if(normalize){
       if(meter.touched+fee!=goal[i.instr_id])std::abort();
       debt=fee;maxdebt=std::max(debt,maxdebt);
    }
    if(meter.touched+debt+meter.extra>regmeter::prf_size)std::abort();
    allpeak=std::max(allpeak,meter.touched+debt+meter.extra);
    peak=std::max(peak,meter.touched+debt);
 }
 void step(){total+=debt;}
 void branch(const ooo_model_instr&i){
   last=i.instr_id;
   if(i.instr_id>=1000000||!i.is_branch)return;
   branches++;
   tracehash=(tracehash*U(0x9e3779b185ebca87ULL))^(i.instr_id*31+U(i.branch)*2+U(i.branch_taken));
 }
 void miss(const ooo_model_instr&i){
   if(i.instr_id>=1000000){tail++;return;}
   misses++;misshash=(misshash*U(0x9e3779b185ebca87ULL))^i.instr_id;
 }
 void done(){
   for(auto v:{peak,maxdebt,debt,total,extra_stalls,allpeak,misses,tail,branches,tracehash,misshash,last,renamed_last})
      std::printf(" %llu",(unsigned long long)v);
 }
};
inline Balance tax{};
}
