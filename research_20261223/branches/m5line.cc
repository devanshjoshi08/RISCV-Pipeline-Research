// A and B carry the same increasing request ID. A pulse never feeds the final polling address.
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
static unsigned idbits(){U x;asm volatile("mrs %0, TPIDR_EL0":"=r"(x)::"memory");return x&0xfffffu;}
constexpr int warm=128,n=512,total=warm+n;
constexpr int wait_lo=240,wait_hi=464,nwait=(wait_hi-wait_lo)/8+1,full=480;
constexpr int delays[]={144,192,216,240};
constexpr int offsets[]={0,0,1,-1,8,16,0};
constexpr int layouts[]={0,7,8};
alignas(16384) U page[2048];
alignas(128) atomic<U> start,stop;
alignas(128) unsigned rx[2];
template<int d> __attribute__((noinline)) void worker(U*a,U*b){
 atomic_ref<U> request(*a);
 for(U i=1;i<=total;i++){
    U v,x;
    do{v=request.load(memory_order_acquire);asm volatile("mov %x0,%x1":"=r"(x):"r"(v));}while(v!=i);
    U addr;
    asm volatile(".rept %c3\nadd %x1,%x1,#1\n.endr\nsub %x1,%x1,#%c3\nadd %x0,%x2,%x1,lsr #32"
          :"=&r"(addr),"+&r"(x):"r"(b),"i"(d):"memory");
    atomic_ref<U>(*reinterpret_cast<U*>(addr)).store(x,memory_order_release);
 }
}
struct Result{double ns;unsigned hit;};
template<int w,int kind,bool barrier> __attribute__((noinline)) Result client(U*a,U*b,U*p){
 atomic_ref<U> request(*a);
 U previous=0,hits=0;C::time_point begin;
 for(U i=1;i<=total;i++){
    if(i==warm+1){hits=0;begin=C::now();}
    request.store(i,memory_order_release);
    U x;
    if constexpr(barrier){
       asm volatile("dsb ish":::"memory");
       x=request.load(memory_order_relaxed);
    }else x=previous;
    U probe;
    asm volatile(".rept %c3\nadd %x0,%x0,#1\n.endr\nadd %x1,%x2,%x0,lsr #32"
          :"+&r"(x),"=&r"(probe):"r"(p),"i"(w):"memory");
    if constexpr(kind==0)asm volatile("nop"::"r"(probe):"memory");
    if constexpr(kind==1){
       U older=atomic_ref<U>(*reinterpret_cast<U*>(probe)).load(memory_order_relaxed);
       asm volatile(""::"r"(older):"memory");
    }
    if constexpr(kind==2)asm volatile("prfm pldl1keep,[%0]"::"r"(probe):"memory");
    U final;
    asm volatile(".rept %c3\nadd %x0,%x0,#1\n.endr\nadd %x1,%x2,%x0,lsr #32"
          :"+&r"(x),"=&r"(final):"r"(b),"i"(full-w):"memory");
    atomic_ref<U> reply(*reinterpret_cast<U*>(final));
    U v=reply.load(memory_order_acquire);
    // Capture the observed value before every comparison.
    asm volatile("mov %x0,%x1":"=r"(previous):"r"(v));
    hits+=v==i;
    while(v!=i){
       v=reply.load(memory_order_acquire);
       asm volatile("mov %x0,%x1":"=r"(previous):"r"(v));
    }
 }
 return {chrono::duration<double,nano>(C::now()-begin).count()/n,unsigned(hits)};
}
using W=void(*)(U*,U*);
using F=Result(*)(U*,U*,U*);
template<size_t...I>constexpr auto cs(index_sequence<I...>){
 return array<F,sizeof...(I)>{client<wait_lo+8*(I%nwait),(I/nwait)%3,(I<3*nwait)>...};
}
constexpr auto cfn=cs(make_index_sequence<6*nwait>{});
constexpr W wfn[]={worker<144>,worker<192>,worker<216>,worker<240>};
struct Job{int d,w,k,g,chain;};
int main(){
 mt19937 gen(641138);
 puts("trial,base,chain,Bpos,D,W,arm,offset,ns,hit,n,tx0,tx1,rx0,rx1");
 for(int t=0;t<10;t++){
    int base=16*(gen()%64);U*a=page+base;
    start=0;stop=0;
    vector<Job> jobs;
    for(int chain:{0,1})for(int g:layouts)for(int k=0;k<7;k++)for(int d=0;d<4;d++)for(int j=0;j<nwait;j++)jobs.push_back({d,j,k,g,chain});
    shuffle(jobs.begin(),jobs.end(),gen);
    thread peer([&]{
       U h=1;
       for(auto j:jobs){
          while(start.load(memory_order_acquire)!=h){}
          rx[0]=idbits();wfn[j.d](a,a+256+j.g);rx[1]=idbits();
          stop.store(h++,memory_order_release);
       }
    });
    U h=1;
    for(auto j:jobs){
        U*b=a+256+j.g;
        a[0]=b[0]=0;
        unsigned c0=idbits();start.store(h,memory_order_release);
        int kind=j.k==0?0:j.k==6?2:1;
        auto r=cfn[(kind+3*j.chain)*nwait+j.w](a,b,b+offsets[j.k]);
        unsigned c1=idbits();
        while(stop.load(memory_order_acquire)!=h){}
        h++;
        printf("%d,%d,%d,%d,%d,%d,%d,%d,%.6f,%u,%d,%u,%u,%u,%u\n",t,base*8,j.chain,j.g*8,delays[j.d],wait_lo+8*j.w,j.k,8*offsets[j.k],r.ns,r.hit,n,c0,c1,rx[0],rx[1]);
    }
    peer.join();fflush(stdout);
 }
}

