#include "outparam.hh"
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
template<class T>Runner<T> entries[]{
   operate<T,0,0>,operate<T,0,1>,operate<T,0,2>,
   operate<T,1,0>,operate<T,1,1>,operate<T,1,2>,
   operate<T,2,0>,operate<T,2,1>,operate<T,2,2>
};
struct Case{int width,d,init,route,h;};
constexpr int N=50000,W=8000;
static inline void sync_data(){asm volatile("dsb ish\n\tisb":::"memory");}
template<class T> void measure(Case c,U seed,int rep){
   U initial=seed*87853+4013;
   U threshold=c.h*1024;
   auto f=entries<T>[c.init*3+c.route];
   Callback<T> cb=c.d==1?choose<T,1>:choose<T,5>;
   f(cb,W,seed-W,threshold,initial,0);
   sync_data();auto a=std::chrono::steady_clock::now();sync_data();
   U result=f(cb,N,seed,threshold,initial,0);
   sync_data();auto b=std::chrono::steady_clock::now();
   auto dt=std::chrono::duration_cast<std::chrono::nanoseconds>(b-a).count();
   U sum=0;int count=0;
   for(int i=0;i<N;i++){
       U x=seed+i;
       auto away=c.d==1?select_slot<1>(x,threshold):select_slot<5>(x,threshold);
       if(!away){sum+=T(x);count++;}else{assert(c.init!=0);sum+=c.init==1?0:T(initial);}
   }
   assert(sum==result);
   std::printf("%d,%d,%d,%d,%d,%d,%d,%llu,%d,%lld,%llu\n",rep,c.width,c.d,c.init,c.route,c.h,count,seed,N,dt,result);
}
int main(int argc,char**argv){
   assert(argc==2);std::mt19937 prng(std::strtoul(argv[1],nullptr,0));
   std::vector<Case> cases;
   for(int width:{4,8})for(int d:{1,5})for(int a=0;a<3;a++)for(int p=0;p<3;p++)for(int h:{0,32,63,64})if(a||h==64)cases.push_back({width,d,a,p,h});
   puts("rep,width,depth,init,route,hits,count,seed,n,dt,result");
   for(int r=0;r<13;r++){
      std::shuffle(cases.begin(),cases.end(),prng);U seed=0x1000000+(prng()&0x3fffffff);
      for(auto c:cases)if(c.width==4)measure<I>(c,seed,r);else measure<U>(c,seed,r);
   }
}
