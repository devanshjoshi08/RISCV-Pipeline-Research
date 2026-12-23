#include <array>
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
constexpr int waits[]={0,16,32,48,56,64,72,80,96,112,128};
constexpr int nw=sizeof(waits)/sizeof(*waits),nm=15;
template<int m,int n> __attribute__((noinline)) U consume(const U*p,atomic_ref<U> ready,atomic_ref<U> ack,U b){
 U s=0;
 for(U i=1;i<=warm+N;i++){
    U seen,dep;do{
       seen=ready.load(memory_order_acquire);
       // Hide equality to the reference count, preserving dependence on the loaded token.
       asm volatile("mov %x0,%x1":"=r"(dep):"r"(seen));
    }while(seen!=b+i);
    constexpr int style=m/3, what=m%3;
    uint64x2_t a{};U addr=dep;
    if constexpr(what==0)asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p):"memory");
    if constexpr(style==0){
       asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(addr):"i"(n):"memory");
    }
    if constexpr(style==1){
       asm volatile(".rept %c1\nnop\n.endr\nsub %x0,%x0,#0":"+r"(addr):"i"(n):"memory");
    }
    if constexpr(style==2){
       asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\n.rept %c2\nnop\n.endr\nsub %x0,%x0,#%c1":"+r"(addr):"i"(n),"i"(128-n):"memory");
    }
    if constexpr(style==3){
       constexpr U mul=3,inv=0xaaaaaaaaaaaaaaabULL;
       static_assert(mul*inv==1);
       asm volatile(".rept %c1\nmul %x0,%x0,%x2\nmul %x0,%x0,%x3\n.endr":"+&r"(addr):"i"(n/2),"r"(mul),"r"(inv):"memory");
    }
    if constexpr(style==4){
       U a1=dep,a2=dep,a3=dep;
       asm volatile(".rept %c4\nadd %x0,%x0,#1\nadd %x1,%x1,#1\nadd %x2,%x2,#1\nadd %x3,%x3,#1\n.endr\nsub %x0,%x0,#%c4":"+&r"(addr),"+&r"(a1),"+&r"(a2),"+&r"(a3):"i"(n/4):"memory");
    }
    asm volatile("add %x0,%x1,%x2,lsr #32":"=r"(addr):"r"(p),"r"(addr):"memory");
    if constexpr(what==0)asm volatile("ldrb wzr,[%0,#15]"::"r"(addr):"memory");
    if constexpr(what==1)asm volatile("ldr %q0,[%1]":"=w"(a):"r"(addr):"memory");
    if constexpr(what==2){
       U h;asm volatile("ldr %x0,[%1,#8]":"=r"(h):"r"(addr):"memory");s+=h;
    }else s+=a[0]+a[1];
    ack.store(i+b,memory_order_release);
 }
 return s;
}
using Fn=U(*)(const U*,atomic_ref<U>,atomic_ref<U>,U);
template<size_t... I> constexpr auto all(index_sequence<I...>){return array<Fn,sizeof...(I)>{consume<I/nw,waits[I%nw]>...};}
constexpr auto run=all(make_index_sequence<nm*nw>{});
struct Job{int offset,mode,n;double ns;};
void bench(int trial,int base,mt19937&g){
 atomic_ref<U> ready(rows[base+128]),ack(rows[base+384]);ready.store(0);ack.store(0);
 U sum=0;vector<Job> jobs;
 for(int j:{1,5,9,13})for(int m=0;m<3;m++)for(int k=0;k<nw;k++){

   jobs.push_back({j,m,k,0});
 }
 shuffle(jobs.begin(),jobs.end(),g);
 vector<double> out;out.reserve(jobs.size());
 thread peer([&]{
   U b=0,s=0;
   for(auto q:jobs){
     s+=run[q.mode*nw+q.n](rows+base+q.offset+6,ready,ack,b);
     b+=N+warm;
   }
   sum=s;
 });
 Clock::time_point time;U b=0;
 for(auto q:jobs){
  auto*p=rows+base+q.offset;
  for(U i=1;i<=warm+N;i++){
    while(ack.load(memory_order_acquire)!=i+b-1){}
    if(i==warm+1)time=Clock::now();
    asm volatile("stp %x1,%x2,[%0]\nstp %x3,%x4,[%0,#16]\nstp %x5,%x6,[%0,#32]\nstp %x7,%x8,[%0,#48]"::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory");
    asm volatile("dsb ish":::"memory");ready.store(b+i,memory_order_release);
  }
  b+=N+warm;
  while(ack.load(memory_order_acquire)!=b){}
  out.push_back(chrono::duration<double,nano>(Clock::now()-time).count()/N);
 }
 peer.join();
 U v=U(warm+N)*(warm+N+1)/2;
 assert(sum==jobs.size()/3*(5*v+33*(warm+N)));
 int j=0;for(auto q:jobs)printf("%d,%d,%d,%d,%d,%.6f\n",trial,8*base,q.mode,waits[q.n],q.offset*8,out[j++]);
}
int main(){
 mt19937 g(120903);
 puts("trial,base,kind,adds,offset,ns");
 for(int t=0;t<10;t++){bench(t,16*(g()%64),g);fflush(stdout);}
}
