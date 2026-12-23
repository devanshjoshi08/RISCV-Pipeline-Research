#include <algorithm>
#include <chrono>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
using U=uint64_t;
using Fn=U(void*,void*,U,U,U,U);
#include "dclass.hh"
constexpr U N=100000,W=12000;
static inline void fence(){asm volatile("dsb ish\n\tisb":::"memory");}
int main(int argc,char**argv){
   assert(argc==2);
   std::mt19937 rng(std::strtoul(argv[1],nullptr,0));
   alignas(128) unsigned char mem[256]{};
   std::puts("rep,variant,gap,kind,arm,seed,n,dt,result,stored");
   for(unsigned r=0;r<15;r++){
      std::shuffle(std::begin(panel),std::end(panel),rng);
      U seed=0x100000+(rng()&0x3fffffff);
      for(auto [i,g,kind,arm]:panel){
         auto* p=mem+(!std::strcmp(arm,"unaligned")?1:0);
         auto f=probes[i];
         std::memset(mem,0,sizeof(mem));
         f(p,p,W,seed-W,1,0);
         std::memset(mem,0,sizeof(mem));fence();
         auto a=std::chrono::steady_clock::now();fence();
         U value=f(p,p,N,seed,1,0);
         fence();auto b=std::chrono::steady_clock::now();
         auto dt=std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();
         U stored=0,upper=0;std::memcpy(&stored,p,8);std::memcpy(&upper,p+8,8);
         assert(value==seed+N);assert(stored==(std::strcmp(arm,"reg")?value:0));assert(!upper);
         std::printf("%u,%d,%d,%s,%s,%llu,%llu,%lld,%llu,%llu\n",r,i,g,kind,arm,seed,N,dt,value,stored);
      }
   }
}
