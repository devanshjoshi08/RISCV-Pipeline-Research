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
using U=std::uint64_t;
using namespace std;
using Clock=chrono::steady_clock;
alignas(16384) static U rows[2048];
constexpr int warm=160,L=2048;
constexpr int waits[]={0,32,48,56,60,64,68,72,80,96,128,192,256};
constexpr int nw=size(waits);
struct Job{int trial,job,pace;};
struct Trace{U spins;double ns;};
struct alignas(128) Rec{U value,wait;};
template<int n> __attribute__((noinline))
Rec consume(U*p,U*ready,U*ack,U b){
    U count=0,sum=0;
    for(U k=b+1;k<=b+L+warm;k++){
        U x,z;
        asm volatile("1: ldapr %0,[%3]\n add %1,%1,#1\n cmp %0,%4\n b.ne 1b\n"
          ".rept %c7\n add %0,%0,#1\n.endr\n sub %0,%0,#%c7\n add %0,%5,%0,lsr #32\n"
          "ldr %2,[%0]\n stlr %4,[%6]"
          :"=&r"(x),"+&r"(count),"=&r"(z):"r"(ready),"r"(k),"r"(p),"r"(ack),"i"(n):"cc","memory");
        sum+=z;
    }
    return {sum,count};
}
constexpr int styles[]={0,1,2,3,4,5,6,7,8,9};
template<int pace> __attribute__((always_inline)) inline U spin(U*ack,U want){
    U n=0,t;
    if constexpr(pace==0){
        asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b"
          :"=&r"(t),"+&r"(n):"r"(ack),"r"(want):"cc","memory");
    }else if constexpr(pace==1){
        asm volatile("1: ldar %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b"
          :"=&r"(t),"+&r"(n):"r"(ack),"r"(want):"cc","memory");
    }else if constexpr(pace==2){
        asm volatile("1: ldr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b\n dmb ishld"
          :"=&r"(t),"+&r"(n):"r"(ack),"r"(want):"cc","memory");
    }else if constexpr(pace<=6){
        constexpr int gap=4<<(pace-3);
        asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.eq 2f\n .rept %c4\n nop\n .endr\n b 1b\n2:"
          :"=&r"(t),"+&r"(n):"r"(ack),"r"(want),"i"(gap):"cc","memory");
    }else{
        constexpr int gap=2<<(pace-7);U addr=U(ack);
        asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%4\n b.eq 2f\n"
          "add %2,%3,%0,lsr #32\n .rept %c5\n add %2,%2,#1\n .endr\n sub %2,%2,#%c5\n b 1b\n2:"
          :"=&r"(t),"+&r"(n),"+&r"(addr):"r"(ack),"r"(want),"i"(gap):"cc","memory");
    }
    return n;
}
template<int pace> __attribute__((noinline))
Trace publish(U*p,U*ready,U*ack,U b){
    Clock::time_point t;
    U spins=0;
    for(U k=b+1;k<=b+warm+L;k++){
        spins+=spin<pace>(ack,k-1);
        if(k==b+warm+1)t=Clock::now();
        asm volatile("str %0,[%1]\n stlr %0,[%2]"::"r"(k),"r"(p),"r"(ready):"memory");
    }
    spin<pace>(ack,b+L+warm);
    double time=chrono::duration<double,nano>(Clock::now()-t).count()/L;
    return {spins,time};
}
template<size_t...I> constexpr auto readers(index_sequence<I...>){return array{consume<waits[I]>...};}
template<size_t...I> constexpr auto writers(index_sequence<I...>){return array{publish<styles[I]>...};}
constexpr auto readfn=readers(make_index_sequence<nw>{});
[[maybe_unused]] constexpr auto writefn=writers(make_index_sequence<size(styles)>{});
#ifndef HINGE_RECEIVE_ONLY
int main(int argc,char**argv){
    int seed=argc>=2?atoi(argv[1]):712221,repeats=argc>=3?atoi(argv[2]):16;
    mt19937 r(seed);
    U*p=rows+16*(r()%36);
    U*ready=p+128,*ack=p+384;
    vector<Job>list;
    for(int i=0;i<repeats;i++){
        auto lo=list.size();
        for(int k=0;k<nw;k++)for(int m:styles)list.push_back({i,k,m});
        shuffle(list.begin()+lo,list.end(),r);
    }
    vector<Rec>a(list.size());
    vector<Trace>z(list.size());
    thread peer([&]{
        for(size_t i=0;i<list.size();i++)a[i]=readfn[list[i].job](p,ready,ack,i*(warm+L));
    });
    for(size_t i=0;i<list.size();i++)z[i]=writefn[list[i].pace](p,ready,ack,i*(warm+L));
    peer.join();
    puts("trial,pace,delay,sender,reader,ns");
    for(size_t i=0;i<list.size();i++){
        auto h=list[i];U s=warm+L;
        assert(a[i].value==(2*s*i+1+s)*s/2);
        printf("%d,%d,%d,%.6f,%.6f,%.6f\n",h.trial,h.pace,waits[h.job],z[i].spins/double(s),a[i].wait/double(s),z[i].ns);
    }
}

#endif
