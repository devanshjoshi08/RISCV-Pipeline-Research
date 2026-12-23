#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstdio>
namespace lag {
using U=uint64_t;
struct Probe {
 bool oracle=std::getenv("LAG_INSTANT");
 U warm_count=0,hot_count=0,miss_count=0,branches=0,miss_hash=0,branch_hash=0,first_id=0;
 U waiting=0,start=0,hit=0,arrive=0,ready=0;
 U total=0,early=0,delivered=0,checks=0,pre=0,fixed=0,queue=0;
 U global_full=0,rob=0,lq=0,sq=0,misc=0,prf=0,curr=0;
 U pre_full=0,ready_full=0,pre_rob=0,ready_rob=0,pre_lq=0,ready_lq=0,pre_sq=0,ready_sq=0;
 U w0=0,w1=0,r0=0,r1=0,l0=0,l1=0,s0=0,s1=0;
 void intro(U id,bool branch,bool is_warm){
   if(is_warm){warm_count++;return;}
   if(!hot_count)first_id=id;
   hot_count++;
   if(branch&&id<1000000){
      branches++;branch_hash=branch_hash*U(0x9e3779b185ebca87ULL)+id;
   }
 }
 void miss(U id){
   if(id>=1000000)return;
   miss_count++;miss_hash=miss_hash*U(0x9e3779b185ebca87ULL)+id;
 }
 void observe(U id,U t){
   if(waiting||!id)std::abort();
   waiting=id;start=t;hit=arrive=ready=0;
   w0=w1=r0=r1=l0=l1=s0=s1=0;
 }
 void lookup(U id,U t){if(waiting==id)hit=t;}
 void promote(U id,U t,U latency){
   if(waiting==id){arrive=t;ready=t+std::max<U>(1,latency);}
 }
 void blocked(U t,int cause){
   global_full++;
   rob+=cause==1;lq+=cause==2;sq+=cause==3;misc+=cause==0;prf+=curr==t;
   if(!waiting)return;
   if(ready&&ready<=t){w1++;r1+=cause==1;l1+=cause==2;s1+=cause==3;}
   else{w0++;r0+=cause==1;l0+=cause==2;s0+=cause==3;}
 }
 void discharge(U id,U now,bool dib){
   if(id!=waiting)std::abort();
   delivered++;total+=now-start;
   if(dib){
     if(!hit||hit<start||hit>arrive||arrive>ready||ready>now||w1>now-ready)std::abort();
     early++;checks+=hit-start;pre+=arrive-hit;fixed+=ready-arrive;queue+=now-ready;
     pre_full+=w0;ready_full+=w1;pre_rob+=r0;ready_rob+=r1;pre_lq+=l0;ready_lq+=l1;pre_sq+=s0;ready_sq+=s1;
   }
   waiting=0;
 }
 void show(){
   std::printf("LAGTEST");
   for(auto v:{warm_count,hot_count,miss_count,branches,miss_hash,branch_hash,first_id,total,early,delivered,checks,pre,fixed,queue,global_full,rob,lq,sq,misc,prf,pre_full,ready_full,pre_rob,ready_rob,pre_lq,ready_lq,pre_sq,ready_sq})
      std::printf(" %llu",(unsigned long long)v);
   std::puts("");
 }
};
inline Probe stats{};
}
