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
constexpr int warm=128,N=1024;
template<int kind> void run(int trial,int base,mt19937& g){
 atomic_ref<U> ready(rows[base+128]),ack(rows[base+384]);ready.store(0);ack.store(0);
 auto*addr=reinterpret_cast<uint8_t*>(&rows)+base*8;
 vector<int> order;for(int j=0;j<64;j++)order.push_back(j);shuffle(order.begin(),order.end(),g);
 U sum=0;double times[64]{};
 thread peer([&]{
   U b=0,s=0;
   for(int j:order){
     auto*p=addr+j+48;
     for(U i=1;i<=warm+N;i++){
       while(ready.load(memory_order_acquire)!=b+i){}
       if constexpr(kind==1)asm volatile("prfm pldl1keep,[%0]"::"r"(p+16):"memory");
       if constexpr(kind==2)asm volatile("prfm pldl1strm,[%0]"::"r"(p+16):"memory");
       if constexpr(kind==3)asm volatile("prfm pldl2keep,[%0]"::"r"(p+16):"memory");
       if constexpr(kind==4)asm volatile("ldrb wzr,[%0]"::"r"(p+15):"memory");
       if constexpr(kind==5)asm volatile("ldr xzr,[%0]"::"r"(p+16):"memory");
       if constexpr(kind==6)asm volatile("ldrb wzr,[%0]"::"r"(p+16):"memory");
       if constexpr(kind==7)asm volatile("ldrb wzr,[%0]"::"r"(p+32):"memory");
       if constexpr(kind==8)asm volatile("ldrb wzr,[%0]"::"r"(p):"memory");
       uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p):"memory");s+=a[0]+a[1];
       if constexpr(kind==9)asm volatile("ldrb wzr,[%0]"::"r"(p+15):"memory");
       ack.store(i+b,memory_order_release);
     }
     b+=N+warm;
   }
   sum=s;
 });
 Clock::time_point time;U b=0;
 for(int j:order){
  auto*p=addr+j;
  for(U i=1;i<=warm+N;i++){
    while(ack.load(memory_order_acquire)!=i+b-1){}
    if(i==warm+1)time=Clock::now();
    asm volatile("stp %x1,%x2,[%0]\nstp %x3,%x4,[%0,#16]\nstp %x5,%x6,[%0,#32]\nstp %x7,%x8,[%0,#48]"::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory");
    U s=b+i;
    ready.store(s,memory_order_release);
  }
  b+=N+warm;
  while(ack.load(memory_order_acquire)!=b){}
  times[j]=chrono::duration<double,nano>(Clock::now()-time).count()/N;
 }
 peer.join();
 U v=U(warm+N)*(warm+N+1)/2;
 assert(sum==64*(2*v+13*(warm+N)));
 for(int j:order)printf("%d,%d,%d,%d,%.6f\n",trial,8*base,kind,j,times[j]);
}
int main(){
 mt19937 g(51289);
 vector<int> order;for(int k=0;k<10;k++)order.push_back(k);
 puts("trial,base,kind,offset,ns");
 for(int t=0;t<8;t++){
    int base=16*(g()%64);shuffle(order.begin(),order.end(),g);
    for(int k:order){
       void(*fn[])(int,int,mt19937&)={run<0>,run<1>,run<2>,run<3>,run<4>,run<5>,run<6>,run<7>,run<8>,run<9>};
       fn[k](t,base,g);
    }
    fflush(stdout);
 }
}
