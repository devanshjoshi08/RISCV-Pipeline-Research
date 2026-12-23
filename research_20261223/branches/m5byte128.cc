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
       if constexpr(kind==1||kind==2){
          U l,h;
          if constexpr(kind==1)asm volatile("ldr %x0,[%2]\nldr %x1,[%2,#8]":"=&r"(l),"=r"(h):"r"(p):"memory");
          else asm volatile("ldp %x0,%x1,[%2]":"=r"(l),"=r"(h):"r"(p):"memory");
          s+=l+h;
       }else if constexpr(kind==3||kind==4){
          U x;asm volatile("ldr %x0,[%1]":"=r"(x):"r"(p+(kind==3?8:0)):"memory");s+=x;
       }else if constexpr(kind==5){
          uint32_t x;asm volatile("ldr %w0,[%1]":"=r"(x):"r"(p+12):"memory");s+=x;
       }else{
          uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p):"memory");s+=a[0]+a[1];
       }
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
    if constexpr(kind==6)asm volatile("dmb ish":::"memory");
    if constexpr(kind==7)asm volatile("dsb ish":::"memory");
    if constexpr(kind==8)asm volatile(".rept 64\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#64":"+r"(s)::"memory");
    if constexpr(kind==9)asm volatile(".rept 256\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#256":"+r"(s)::"memory");
    ready.store(s,memory_order_release);
  }
  b+=N+warm;
  while(ack.load(memory_order_acquire)!=b){}
  times[j]=chrono::duration<double,nano>(Clock::now()-time).count()/N;
 }
 peer.join();
 U v=U(warm+N)*(warm+N+1)/2;
 assert(sum==64*(kind==5?0:kind==3?v+7*(warm+N):kind==4?v+6*(warm+N):2*v+13*(warm+N)));
 for(int j:order)printf("%d,%d,%d,%d,%.6f\n",trial,8*base,kind,j,times[j]);
}
int main(){
 mt19937 g(332618);
 vector<int> order;for(int k=0;k<10;k++)order.push_back(k);
 puts("trial,base,kind,offset,ns");
 for(int t=0;t<8;t++){
    int base=8+16*(g()%64);shuffle(order.begin(),order.end(),g);
    for(int k:order){
       void(*fn[])(int,int,mt19937&)={run<0>,run<1>,run<2>,run<3>,run<4>,run<5>,run<6>,run<7>,run<8>,run<9>};
       fn[k](t,base,g);
    }
    fflush(stdout);
 }
}
