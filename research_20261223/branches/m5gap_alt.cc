// Matched address/data dependency experiment, no intervening payload.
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
using C=chrono::steady_clock;
static unsigned idbits(){
 U x;asm volatile("mrs %0, TPIDR_EL0":"=r"(x)::"memory");return x&0xfffffu;
}
constexpr int warm=192,n=1536,total=warm+n;
alignas(16384) U page[2048];
alignas(128) atomic<U> start,stop;
alignas(128) unsigned rx[2];
constexpr int AS[]={0,16,32,48,64,80,96,112,128,144,160,176,192,208,224,240,256};
constexpr int BS[]={0,16,32,48,56,64,72,80,96,112,128,144,152,160,168,176,184,192,200,208,216,224,240,256};
constexpr int na=size(AS),nb=size(BS);
template<bool rev,int a,int b>
__attribute__((noinline,aligned(64))) void loop(U*p){
 atomic_ref<U> ready(p[128]);
 for(U i=1;i<=total;i++){
    U seen,x;
    do{
      seen=ready.load(memory_order_acquire);
      asm volatile("mov %x0,%x1":"=r"(x):"r"(seen));
    }while(uint32_t(seen)!=i);
    // Both orientations use the same dynamic arithmetic count.
    asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(x):"i"(a):"memory");
    U address;
    if constexpr(!rev){
       asm volatile("mov %x0,%x1\nlsr %x0,%x0,#32\nadd %x0,%x2,%x0,lsl #7\n.rept %c3\nadd %x1,%x1,#1\n.endr\nsub %x1,%x1,#%c3"
           :"=&r"(address),"+r"(x):"r"(p+384),"i"(b):"memory");
    }else{
       asm volatile("mov %x0,%x1\n.rept %c3\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c3\nlsr %x0,%x0,#32\nadd %x0,%x2,%x0,lsl #7"
           :"=&r"(address),"+r"(x):"r"(p+384),"i"(b):"memory");
    }
    auto* word=reinterpret_cast<U*>(address);
    atomic_ref<U>(*word).store(x,memory_order_release);
 }
}
using Fn=void(*)(U*);
constexpr int num=2*na*nb;
template<size_t...I>constexpr auto list(index_sequence<I...>){
 return array<Fn,sizeof...(I)>{loop<(I>=na*nb),AS[(I/nb)%na],BS[I%nb]>...};
}
constexpr auto fns=list(make_index_sequence<num>{});
int main(){
 mt19937 g(377292);
 puts("trial,base,rev,A,B,ns,tx0,tx1,rx0,rx1");
 for(int t=0;t<12;t++){
    int base=16*(g()%64);U*p=page+base;
    start=0;stop=0;
    vector<int> jobs;for(int j=0;j<num;j++)jobs.push_back(j);
    shuffle(jobs.begin(),jobs.end(),g);
    thread peer([&]{
       U h=1;
       for(int j:jobs){
          while(start.load(memory_order_acquire)!=h){}
          rx[0]=idbits();fns[j](p);rx[1]=idbits();
          stop.store(h++,memory_order_release);
       }
    });
    U h=1;
    for(int j:jobs){
        p[128]=0;for(int q=0;q<8;q++)p[384+q*16]=0;
        atomic_ref<U> ready(p[128]);U prev=0;uint32_t rnd=6429+t;
        unsigned c0=idbits();start.store(h,memory_order_release);
        C::time_point begin;
        for(U i=1;i<=total;i++){
           while(atomic_ref<U>(p[384+16*(prev>>32)]).load(memory_order_acquire)!=prev){}
           if(i==warm+1)begin=C::now();
           rnd=1664525u*rnd+1013904223u;prev=(U(rnd>>29)<<32)|i;ready.store(prev,memory_order_release);
        }
        while(atomic_ref<U>(p[384+16*(prev>>32)]).load(memory_order_acquire)!=prev){}
        double elapsed=chrono::duration<double,nano>(C::now()-begin).count()/n;
        unsigned c1=idbits();
        while(stop.load(memory_order_acquire)!=h){}
        h++;
        printf("%d,%d,%d,%d,%d,%.6f,%u,%u,%u,%u\n",t,base*8,int(j>=na*nb),AS[(j/nb)%na],BS[j%nb],elapsed,c0,c1,rx[0],rx[1]);
    }
    peer.join();fflush(stdout);
 }
}

