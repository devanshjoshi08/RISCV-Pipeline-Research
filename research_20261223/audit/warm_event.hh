#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cassert>
#include <vector>
namespace check {
struct choice {
 uint64_t pc;
 uint32_t id;
 uint8_t y,b,swap,forced;
};
static_assert(sizeof(choice)==16);
struct context {
 uint64_t id,pc,va,pa;
 uint32_t action,draw;
 uint8_t type,warm,implemented,native;
 uint32_t now;
};
static_assert(sizeof(context)==48);
struct experiment {
 std::vector<choice> tape;
 unsigned next=0,seen=0,fast=0,swaps=0,possible=0,hits=0,tail=0,ff=0;
 bool arm_a=false;
 int policy=0;
 context c{};
 FILE *fetch,*pf;
 experiment(){
   auto fp=fopen("choice","rb");assert(fp);
   choice x;
   while(fread(&x,sizeof(x),1,fp))tape.push_back(x);
   assert(feof(fp));fclose(fp);
   arm_a=(std::atoi(getenv("A_STOP"))!=0);policy=std::atoi(getenv("PF_POLICY"));
   fetch=fopen("schedule","wb");pf=fopen("pf","wb");assert(fetch&&pf);
 }
 bool forecast(uint64_t id,uint64_t pc,uint32_t t,bool warm,bool cond,bool y,bool forced,bool old){
   assert(id==seen);++seen;
   if(warm)++fast;
   else assert(id>=500000);
   auto wrote=fwrite(&t,sizeof(t),1,fetch);assert(wrote);
   if(!cond)return old;
   if(next==tape.size()){assert(id>=1500000);++tail;return old;}
   const auto &p=tape[next++];
   assert(p.pc==pc&&p.id==id&&p.y==y&&p.forced==forced);
   if(warm&&id<500000&&p.swap)++swaps;
   return p.b;
 }
 bool stop(uint64_t id,bool warm,bool cond,bool y,bool hit,bool current){
   if(warm && cond){
     const auto &p=tape.at(next-1);assert(p.id==id);assert(current==bool(y&&hit&&p.b));
     if(id<500000&&p.swap&&y&&hit){
       ++possible;
       if(arm_a){++hits;current=!current;}
     }
     ff+=current;
   }
   return current;
 }
 void begin(uint64_t id,uint64_t pc,uint64_t va,uint64_t pa,uint8_t type,bool warm,uint32_t t){
   c={id,pc,va,pa,0,0,type,uint8_t(warm),0,0,t};
 }
 bool explore(unsigned draw,bool natural){
   c.draw=draw;c.native=natural;
   c.implemented=policy==1?false:natural;
   return c.implemented;
 }
 void end(uint32_t action,uint64_t pc){
   assert(pc==c.pc);c.action=action;
   auto ok=fwrite(&c,sizeof(c),1,pf);assert(ok);
 }
 ~experiment(){
   fclose(fetch);fclose(pf);
   fprintf(stderr,"WARMGATE %u %u %u %u %u %u %u %u\n",next,seen,fast,swaps,possible,hits,tail,ff);
 }
};
inline experiment& trial(){static experiment e;return e;}
}
