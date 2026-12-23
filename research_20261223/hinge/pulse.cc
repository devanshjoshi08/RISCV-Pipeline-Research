// Defer the *first* sender observation of the word under test.
#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <thread>
#include <vector>
using namespace std;
using U=uint64_t;
using Clock=chrono::steady_clock;
alignas(16384) static U area[2048];
constexpr int warm=96,n=768,steps=n+warm;

constexpr int dst[]={0,144,192,216,240,256};
constexpr int waits[]={0,128,192,224,256,280,296,304,312,320,328,336,344,352,360,368,376,384,392,400,408,416,424,432,440,448};
constexpr const char* kinds[]={"none","ack","ack8","ack64","adj128","far512","acquire","L1","L2","owner","L1_64","L1_128"};
constexpr int nd=size(dst),nw=size(waits),nk=size(kinds),deadline=464;
static unsigned cpu(){U t;asm volatile("mrs %0, TPIDR_EL0":"=r"(t)::"memory");return t&0xfffff;}
template<int d,int kind> __attribute__((noinline)) void receive(U*req,U*ack,U origin){
    for(U want=origin+1;want<=origin+steps;want++){
        U x;
        asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(x):"r"(req),"r"(want):"cc","memory");
        U addr=U(ack);
        if constexpr(kind==1)asm volatile("add %0,%1,%2,lsr #32":"=r"(addr):"r"(ack),"r"(x));
        asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n sub %0,%0,#%c1":"+r"(x):"i"(d):"memory");
        if constexpr(kind==2)asm volatile("add %0,%1,%2,lsr #32":"=r"(addr):"r"(ack),"r"(x));
        asm volatile("stlr %0,[%1]"::"r"(x),"r"(addr):"memory");
    }
}

struct Stats{double ns;U spins,first,old;};
template<int w,int op> __attribute__((noinline)) Stats send(U*req,U*ack,U origin){
    U polls=0,success=0,prior=origin,obsolete=0;Clock::time_point start;
    for(U k=origin+1;k<=origin+steps;k++){
        if(k==origin+warm+1){polls=success=obsolete=0;start=Clock::now();}
        U word=prior+1;
        asm volatile("stlr %0,[%1]"::"r"(word),"r"(req):"memory");
        U v,r,base,one=0;
        asm volatile("dsb ish\n ldr %0,[%2]\n"
                     ".rept %c3\n add %0,%0,#1\n.endr\n"
                     "add %1,%4,%0,lsr #32"
                     :"=&r"(r),"=&r"(base):"r"(req),"i"(w),"r"(ack):"memory");
        if constexpr(op==0)asm volatile("nop"::"r"(base):"memory");
        if constexpr(op==1)asm volatile("ldr %0,[%1]":"=r"(one):"r"(base):"memory");
        if constexpr(op==2)asm volatile("ldr %0,[%1,#8]":"=r"(one):"r"(base):"memory");
        if constexpr(op==3)asm volatile("ldr %0,[%1,#64]":"=r"(one):"r"(base):"memory");
        if constexpr(op==4)asm volatile("ldr %0,[%1,#128]":"=r"(one):"r"(base):"memory");
        if constexpr(op==5)asm volatile("ldr %0,[%1,#512]":"=r"(one):"r"(base):"memory");
        if constexpr(op==6)asm volatile("ldapr %0,[%1]":"=r"(one):"r"(base):"memory");
        if constexpr(op==7)asm volatile("prfm pldl1keep,[%0]"::"r"(base):"memory");
        if constexpr(op==8)asm volatile("prfm pldl2keep,[%0]"::"r"(base):"memory");
        if constexpr(op==9)asm volatile("prfm pstl1keep,[%0]"::"r"(base):"memory");
        if constexpr(op==10)asm volatile("prfm pldl1keep,[%0,#64]"::"r"(base):"memory");
        if constexpr(op==11)asm volatile("prfm pldl1keep,[%0,#128]"::"r"(base):"memory");
        asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n"
                     "add %0,%2,%0,lsr #32"
                     :"+&r"(r):"i"(deadline-w),"r"(ack):"memory");
        U s=0;
        asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b"
          :"=&r"(v),"+&r"(s):"r"(r),"r"(word):"cc","memory");
        polls+=s;success+=s==1;prior=v;
        if constexpr(op==1||op==6){
            obsolete+=(one==word-1);
            assert(one==word||one==word-1);
        }else if constexpr(op>=2&&op<=5)assert(one==0);
    }
    double ns=chrono::duration<double,nano>(Clock::now()-start).count()/n;
    return {ns,polls,success,obsolete};
}
using R=void(*)(U*,U*,U);
using S=Stats(*)(U*,U*,U);
template<size_t...J>constexpr auto rxs(index_sequence<J...>){return array<R,sizeof...(J)>{receive<dst[J%nd],J/nd>...};}
template<size_t...J>constexpr auto txs(index_sequence<J...>){return array<S,sizeof...(J)>{send<waits[J%nw],J/nw>...};}
constexpr auto rx=rxs(make_index_sequence<3*nd>{});
constexpr auto tx=txs(make_index_sequence<nw*nk>{});
struct Job{int t,i,j;Stats a{};unsigned r0=0,r1=0,s0=0,s1=0;};
int main(int argc,char **argv){
    assert(argc==3);
    int trials=atoi(argv[1]);unsigned seed=atoi(argv[2]);
    mt19937 g(seed);vector<Job> jobs;
    for(int t=0;t<trials;t++){
        auto start=jobs.size();
        for(int i=0;i<nd*2;i++)for(int j=0;j<nw*nk;j++)jobs.push_back({t,i,j});
        shuffle(jobs.begin()+start,jobs.end(),g);
    }
    assert(jobs.size()*steps<1ull<<30);
    U *req=area+(g()%48)*16,*ack=req+256;
    thread reader([&]{
        U z=0;
        for(auto &j:jobs){
            j.r0=cpu();rx[j.i<nd?j.i:j.i+nd](req,ack,z);j.r1=cpu();z+=steps;
        }
    });
    U z=0;
    for(auto &j:jobs){
        j.s0=cpu();j.a=tx[j.j](req,ack,z);j.s1=cpu();z+=steps;
    }
    reader.join();
    assert(*req==z&&*ack==z);
    puts("trial,addr,lag,wait,pulse,ns,polls,hit,stale,r0,r1,s0,s1");
    for(auto &j:jobs)
        printf("%d,%d,%d,%d,%s,%.5f,%.5f,%.5f,%.5f,%u,%u,%u,%u\n",j.t,j.i/nd,dst[j.i%nd],waits[j.j%nw],kinds[j.j/nw],j.a.ns,double(j.a.spins)/n,double(j.a.first)/n,double(j.a.old)/n,j.r0,j.r1,j.s0,j.s1);
}
