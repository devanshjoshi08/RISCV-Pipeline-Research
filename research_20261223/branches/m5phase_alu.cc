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
constexpr int warm=192,n=1536,total=warm+n;
alignas(16384) U page[2048];
alignas(128) atomic<U> start,stop;
alignas(128) unsigned rx[2];
template<int k,int q>
__attribute__((noinline,aligned(128))) void loop(U*p){
 constexpr int d=k==0?160+q:k>=6&&k<=9?224+q:k==10?257:k==11?266:256;
 constexpr int amount=k>=6&&k<=9?((k&1)?272:257)-d:q;
 static_assert(amount>=0);
 atomic_ref<U> ready(p[128]),ack(p[384]);
 if constexpr(k>=10)asm volatile(".rept %c0\nnop\n.endr"::"i"(amount):"memory");
 for(U i=1;i<=total;i++){
    U v,x;do{
      v=ready.load(memory_order_acquire);
      asm volatile("mov %x0,%x1":"=r"(x):"r"(v));
    }while(v!=i);
    if constexpr(k==1||k==6||k==7)
       asm volatile(".rept %c0\neor x17,%x1,#1\n.endr"::"i"(amount),"r"(i):"memory","x17");
    if constexpr(k==4)
       asm volatile(".rept %c0\neor x16,%x1,#1\n.endr"::"i"(amount),"r"(i):"memory","x16");
    asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(x):"i"(d):"memory");
    if constexpr(k==2)
       asm volatile(".rept %c0\neor x17,%x1,#1\n.endr"::"i"(amount),"r"(i):"memory","x17");
    ack.store(x,memory_order_release);
    if constexpr(k==3)
       asm volatile(".rept %c0\neor x17,%x1,#1\n.endr"::"i"(amount),"r"(i):"memory","x17");
    if constexpr(k==5||k==8||k==9)
       asm volatile(".rept %c0\neor x16,%x1,#1\n.endr"::"i"(amount),"r"(i):"memory","x16");
 }
}
using Fn=void(*)(U*);
constexpr int num=256+11*32;
template<size_t...I>constexpr auto list(index_sequence<I...>){
 return array<Fn,sizeof...(I)>{loop<(I<256?0:1+(I-256)/32),(I<256?I:I%32)>...};
}
constexpr auto fns=list(make_index_sequence<num>{});
int main(){
 mt19937 g(170534);
 puts("trial,base,kind,q,ns,tx0,tx1,rx0,rx1");
 for(int t=0;t<12;t++){
    int base=16*(g()%64);
    U*p=page+base;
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
        p[128]=p[384]=0;
        atomic_ref<U> ready(p[128]),ack(p[384]);
        unsigned c0=idbits();
        start.store(h,memory_order_release);
        C::time_point begin;
        for(U i=1;i<=total;i++){
           while(ack.load(memory_order_acquire)!=i-1){}
           if(i==warm+1)begin=C::now();
           asm volatile("str %x0,[%1]"::"r"(i),"r"(p):"memory");
           ready.store(i,memory_order_release);
        }
        while(ack.load(memory_order_acquire)!=total){}
        double elapsed=chrono::duration<double,nano>(C::now()-begin).count()/n;
        unsigned c1=idbits();
        while(stop.load(memory_order_acquire)!=h){}
        h++;
        printf("%d,%d,%d,%d,%.6f,%u,%u,%u,%u\n",t,base*8,j<256?0:1+(j-256)/32,j<256?j:j%32,elapsed,c0,c1,rx[0],rx[1]);
    }
    peer.join();fflush(stdout);
 }
}

