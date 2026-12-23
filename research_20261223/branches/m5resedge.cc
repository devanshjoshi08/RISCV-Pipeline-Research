#include <atomic>
#include <algorithm>
#include <vector>
#include <thread>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <array>
#include <cassert>
#include <random>
using namespace std;
using U=uint64_t;
// Timing diagnostic only. XNU libsyscall/os/tsd.h describes low 12+8 bits on arm64.
// These are implementation details. Ignore the diagnostic on other kernels.
static unsigned idbits(){
 U reg;asm volatile("mrs %0, TPIDR_EL0":"=r"(reg)::"memory");return reg&0xfffffu;
}
alignas(128) unsigned rx[2];
using C=chrono::steady_clock;
constexpr int steps[]={0,32,48,72,80,96,128,192,208,224,248,249,250,251,252,253,254,255,256,257,258,259,260,261,262,263,264};
constexpr int warm=192,n=1536,ksteps=size(steps),total=n+warm,kinds=16;
alignas(16384) U page[2048];
alignas(128) atomic<U> start,stop;
template<int d,int k,bool empty> __attribute__((noinline)) U consume(U*p){
 U sum=0;
 atomic_ref<U> ready(p[128]),ack(p[384]);
 for(U i=1;i<=total;i++){
    U v,x;do{v=ready.load(memory_order_acquire);asm volatile("mov %x0,%x1":"=r"(x):"r"(v));}while(v!=i);
    if constexpr(k==1)asm volatile("prfm pstl1keep,[%0]"::"r"(p+384):"memory");
    if constexpr(k==2)asm volatile("prfm pldl1keep,[%0]"::"r"(p+384):"memory");
    if constexpr(k==3)asm volatile("str %x0,[%1]"::"r"(i),"r"(p+385):"memory");
    if constexpr(k==4)asm volatile("str %x0,[%1]"::"r"(i),"r"(p+392):"memory");
    if constexpr(k==5)asm volatile("str %x0,[%1]"::"r"(i),"r"(p+400):"memory");
    if constexpr(k==6){U value=ack.load(memory_order_relaxed);asm volatile(""::"r"(value):"memory");}
    if constexpr(k==7){U value=ack.load(memory_order_acquire);asm volatile(""::"r"(value):"memory");}
    if constexpr(k==8)asm volatile("prfm pstl1keep,[%0]"::"r"(p+400):"memory");
    if constexpr(k==9)asm volatile("prfm pstl1keep,[%0]"::"r"(p):"memory");
    if constexpr(k==14)ack.store(i-1,memory_order_relaxed);
    if constexpr(k==15)asm volatile("prfm pldl1keep,[%0]"::"r"(p):"memory");
    asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(x):"i"(d):"memory");
    U token=x;
    if constexpr(!empty){
       U value;asm volatile("add %x0,%x1,%x2,lsr #32\nldr %x0,[%x0]":"=r"(value):"r"(p),"r"(x):"memory");
       sum+=value;token=i;
    }
    if constexpr(k==10)sum+=ack.exchange(token,memory_order_release);
    else if constexpr(k==11)sum+=ack.fetch_add(token-(i-1),memory_order_release);
    else if constexpr(k==12){atomic_thread_fence(memory_order_release);ack.store(token,memory_order_relaxed);}
    else if constexpr(k==13)ack.store(token,memory_order_seq_cst);
    else ack.store(token,memory_order_release);
 }
 return sum;
}
using Fn=U(*)(U*);
template<size_t... I>constexpr auto choices(index_sequence<I...>){return array<Fn,sizeof...(I)>{consume<steps[I%ksteps],(I/ksteps)%kinds,(I>=ksteps*kinds)>...};}
constexpr auto fn=choices(make_index_sequence<2*kinds*ksteps>{});
struct Job{int k,t;};
int main(){
 mt19937 g(352933);
 puts("trial,base,kind,adds,ns,tx0,tx1,rx0,rx1");
 for(int r=0;r<10;r++){
    int base=(g()%64)*16;
    U*p=page+base;start=0;stop=0;
    vector<Job> jobs;
    for(int k:{16,21,24})for(int j=0;j<ksteps;j++)jobs.push_back({k,j});
    shuffle(jobs.begin(),jobs.end(),g);
    thread peer([&]{
       U a=1;
       for(auto j:jobs){
          while(start.load(memory_order_acquire)!=a){}
          rx[0]=idbits();U got=fn[j.k*ksteps+j.t](p);
          rx[1]=idbits();U expected=(j.k>=kinds?0:U(total)*(total+1)/2)+((j.k%kinds==10||j.k%kinds==11)?U(total)*(total-1)/2:0);
          assert(got==expected);
          stop.store(a++,memory_order_release);
       }
    });
    U a=1;
    for(auto j:jobs){
       fill_n(p,512,U(0));
       atomic_ref<U> ready(p[128]),ack(p[384]);
       unsigned begin=idbits();start.store(a,memory_order_release);
       C::time_point t;
       for(U i=1;i<=total;i++){
          while(ack.load(memory_order_acquire)!=i-1){}
          if(i==warm+1)t=C::now();
          asm volatile("str %x0,[%1]"::"r"(i),"r"(p):"memory");
          ready.store(i,memory_order_release);
       }
       while(ack.load(memory_order_acquire)!=total){}
       double elapsed=chrono::duration<double,nano>(C::now()-t).count()/n;
       unsigned end=idbits();while(stop.load(memory_order_acquire)!=a){}
       a++;
       printf("%d,%d,%d,%d,%.6f,%u,%u,%u,%u\n",r,base*8,j.k,steps[j.t],elapsed,begin,end,rx[0],rx[1]);
    }
    peer.join();fflush(stdout);
 }
}

