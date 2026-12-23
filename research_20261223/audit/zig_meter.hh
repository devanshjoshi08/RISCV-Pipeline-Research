#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
namespace zig {
using U=uint64_t;
struct Row{
 U tested=0,bad=0,negative=0,possible=0,issued=0,invalid_issued=0,outside=0,high=0;
 U first=0,firstbase=0,firstip=0,firstaddr=0;
 int firstidx=0;
};
struct Meter{
 Row rows[2][4];
 bool wrapped=std::atoi(getenv("PF_POLICY"))==5;
 bool active=false;
 Row *r=nullptr;int idx=0;
 bool check(bool fast,int site,U i,U u){
   r=&rows[int(fast)][site];r->tested++;
   active=i>=64;idx=static_cast<int>(i);
   if(active){r->bad++;r->negative+=idx<0;}
   return (!active||wrapped)&&((U(1)<<(i&63))&u);
 }
 void possible(){if(active)r->possible++;}
 void success(U t,U addr,U ip,U candidate){
   r->issued++;
   if(!active)return;
   r->invalid_issued++;
   r->outside+=(addr>>12)!=(candidate>>12);
   r->high+=candidate>>63;
   if(!r->first){r->first=t;r->firstidx=idx;r->firstbase=addr;r->firstip=ip;r->firstaddr=candidate;}
 }
 ~Meter(){
   auto* f=fopen("zig","w");assert(f);
   for(int fast=0;fast<2;fast++)for(int site=0;site<4;site++){
     auto&r=rows[fast][site];
     fprintf(f,"%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d,%llx,%llx,%llx\n",fast,site,
      r.tested,r.bad,r.negative,r.possible,r.issued,r.invalid_issued,r.outside,r.high,r.first,r.firstidx,r.firstbase,r.firstip,r.firstaddr);
   }
   fclose(f);
 }
};
inline Meter meter;
}
