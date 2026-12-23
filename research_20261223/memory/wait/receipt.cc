#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
using U=std::uint64_t;
using B=std::uint32_t;
using Fn=U(U*,U*,U,U,U,U,U,U);
extern "C" {Fn alias_wait0,alias_wait1,alias_wait2,alias_wait3,alias_wait4,alias_wait5,alias_wait6,alias_wait7,alias_wait8,alias_wait9;}
Fn* units[]={alias_wait0,alias_wait1,alias_wait2,alias_wait3,alias_wait4,alias_wait5,alias_wait6,alias_wait7,alias_wait8,alias_wait9};
struct Case {int j,h,mask;U d;};
constexpr U N=30000,W=6500;
static inline void fence(){asm volatile("dsb ish\n\tisb":::"memory");}
int main(int argc,char**argv){
   std::mt19937 gen(argc>1?std::strtoul(argv[1],nullptr,0):537241);
   std::vector<Case> cases;
   for(int j=0;j<10;j++)for(int h:{0,63,64})for(int m:{0,1})
      for(U d:{U(0),1ULL<<32,U(1)})cases.push_back({j,h,m,d});
   printf("rep,variant,hits,mask,delta,initial,aliases,n,ns,result\n");
   alignas(128) U buf[16]{};
   for(unsigned rep=0;rep<11;rep++){
      std::shuffle(cases.begin(),cases.end(),gen);
      const U init=1000000+(gen()&0x3fffffff);
      for(auto [j,h,m,d]:cases){
         auto f=units[j];U cut=U(h)*1024;
         f(buf,buf,d,init-W,cut,0,W,m);
         buf[0]=buf[1]=0;fence();
         auto a=std::chrono::steady_clock::now();fence();
         U result=f(buf,buf,d,init,cut,0,N,m);
         fence();auto b=std::chrono::steady_clock::now();
         auto ticks=std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();
         U x=init,other=0;unsigned hits=0;
         for(unsigned i=0;i<N;i++){
             B z=B(++x);
             for(int q=0;q<(j>=5?5:1);q++)z=(z^(z>>16))*B(0x7feb352d);
             z^=z>>15;
             if((z&0xffff)<cut){x+=d;hits++;}else other=x+d;
         }
         assert(x==result&&buf[0]==x&&buf[1]==other);
         printf("%u,%d,%d,%d,%llu,%llu,%u,%llu,%lld,%llu\n",rep,j,h,m,d,init,hits,N,ticks,result);
      }
   }
}
