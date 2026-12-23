#include <thread>
#include <atomic>
#include <chrono>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <random>
#include <algorithm>
#include <vector>
#include <arm_neon.h>
using namespace std;
using U=uint64_t;
using Clock=chrono::steady_clock;
alignas(16384) U rows[2048];
constexpr int warm=192,N=2048;
template<int kind> inline __attribute__((always_inline)) void produce(U*p,U i){
 if constexpr(kind==0)asm volatile("str %x1,[%0]\nstr %x2,[%0,#8]\nstr %x3,[%0,#16]\nstr %x4,[%0,#24]\nstr %x5,[%0,#32]\nstr %x6,[%0,#40]\nstr %x7,[%0,#48]\nstr %x8,[%0,#56]"::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory");
 if constexpr(kind==1)asm volatile("stp %x1,%x2,[%0]\nstp %x3,%x4,[%0,#16]\nstp %x5,%x6,[%0,#32]\nstp %x7,%x8,[%0,#48]"::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory");
 if constexpr(kind>=2){
   uint64x2_t a={i,i+1},b={i+2,i+3},c={i+4,i+5},d={i+6,i+7};
   if constexpr(kind==2)asm volatile("str %q1,[%0]\nstr %q2,[%0,#16]\nstr %q3,[%0,#32]\nstr %q4,[%0,#48]"::"r"(p),"w"(a),"w"(b),"w"(c),"w"(d):"memory");
   if constexpr(kind==3)asm volatile("stp %q1,%q2,[%0]\nstp %q3,%q4,[%0,#32]"::"r"(p),"w"(a),"w"(b),"w"(c),"w"(d):"memory");
 }
}
template<int kind,int mode=0> double test(int base,int off){
 atomic_ref<U> ready(rows[base+128]),done(rows[base+384]);ready.store(0);done.store(0);
 U*p=rows+base+off;U sum=0;
 thread peer([&]{
   U s=0;
   for(U i=1;i<=warm+N;i++){
     while(ready.load(memory_order_acquire)!=i){}
     if constexpr(mode==0)for(int j=0;j<8;j++)s+=p[j];
     if constexpr(mode==1)s+=p[0];
     done.store(i,memory_order_release);
   }
   sum=s;
 });
 Clock::time_point t;
 for(U i=1;i<=warm+N;i++){
   while(done.load(memory_order_acquire)!=i-1){}
   if(i==warm+1)t=Clock::now();
   produce<kind>(p,i);ready.store(i,memory_order_release);
 }
 while(done.load(memory_order_acquire)!=warm+N){}
 auto d=Clock::now()-t;peer.join();
 U v=U(warm+N)*(warm+N+1)/2;
 assert(sum==(mode==0?8*v+28*(warm+N):mode==1?v:0));
 return chrono::duration<double,nano>(d).count()/N;
}
int main(){
 mt19937 g(7851621);
 vector<int> cases;
 for(int j=0;j<6*16;j++)cases.push_back(j);
 puts("trial,base,kind,offset,ns");
 for(int t=0;t<9;t++){
   int base=16*(g()%64);shuffle(cases.begin(),cases.end(),g);
   for(int id:cases){
      int k=id>>4,off=id&15;
      double(*fn[])(int,int)={test<0>,test<1>,test<2>,test<3>,test<1,1>,test<1,2>};
      printf("%d,%d,%d,%d,%.6f\n",t,base*8,k,off*8,fn[k](base,off));
   }
   fflush(stdout);
 }
}
