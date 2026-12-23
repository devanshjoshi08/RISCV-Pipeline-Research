#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstdio>
namespace regmeter {
using U=uint64_t;
constexpr int prf_size=288;
struct Audit {
 bool frontend[256]{},backend[256]{},written[256]{};
 unsigned short owner[prf_size]{};
 U warm=0,hot=0,warmlast=0,first=0,renamed=0,touched=0,destnames=0,srcfirst=0,extra=0,maximum=0,minfree=288;
 U scans=0,probes=0,large=0,maxid=0,cycles=0,large_cycles=0,definite=0,possible=0,blocked=0,would_delay=0,duplicates=0;
 U allnames=0,extras=0,sp_removed=0,actual_src=0,actual_dest=0;
 bool had_large=false,had_break=false,had_maybe=false,stalled=false;
 void step(){
   cycles++;had_large=false;had_break=false;had_maybe=false;stalled=false;
 }
 void visit(const ooo_model_instr &i,unsigned free){
   scans++;
   unsigned need=i.destination_registers.size(),unknown=0;
   for(auto src:i.source_registers){
     if(src<0||src>=prf_size)std::abort();
     probes++;
     if(U(src)>maxid)maxid=src;
     if(src>=256){
       large++;unknown++;
       if(!had_large)large_cycles++;
       had_large=true;
     }else need+=!frontend[src];
   }
   if(need>free&&!had_break){had_break=true;definite++;}
   if(need+unknown>free&&!had_maybe){had_maybe=true;possible++;}
 }
 void account(unsigned free){
   if(touched+extra+free!=prf_size)std::abort();
   if(free<minfree)minfree=free;
   if(extra>maximum)maximum=extra;
 }
 void source(unsigned reg){
   if(!reg||reg>=256)std::abort();
   if(!frontend[reg]){
      if(backend[reg])std::abort();
      frontend[reg]=backend[reg]=true;touched++;srcfirst++;
   }
   actual_src++;
 }
 void dest(unsigned reg,unsigned phys){
   if(!reg||reg>=256||phys>=prf_size||owner[phys])std::abort();
   owner[phys]=reg;
   if(!written[reg]){written[reg]=true;destnames++;}
   if(!frontend[reg]){frontend[reg]=true;touched++;}
   else extra++;
   actual_dest++;
 }
 void retire(unsigned phys){
   if(phys>=prf_size||!owner[phys])std::abort();
   unsigned reg=owner[phys];owner[phys]=0;
   if(backend[reg]){if(!extra)std::abort();extra--;}
   else backend[reg]=true;
 }
 void done(){
   std::printf("REGMETER");
   for(auto v:{warm,hot,warmlast,first,renamed,touched,destnames,srcfirst,extra,maximum,minfree,scans,probes,large,maxid,cycles,large_cycles,definite,possible,blocked,would_delay,duplicates,allnames,extras,sp_removed,actual_src,actual_dest})
      std::printf(" %llu",(unsigned long long)v);
   std::puts("");
 }
};
inline Audit meter{};
}
