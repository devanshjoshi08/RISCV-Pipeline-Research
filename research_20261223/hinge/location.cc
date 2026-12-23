// Isolate allocation time for the ACK address from its data dependence.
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
alignas(16384) static U area[4096];
constexpr int warm=192,reps=2048,steps=warm+reps;
constexpr int delays[]={0,16,32,48,56,60,64,68,80,96,128,152,168,176,184,192,208,224,256,320};
constexpr int ticks=size(delays);
constexpr const char *style[]={"data","addr","both","early","dmb","dmbaddr","remoteData","remoteAddr","remoteBoth","remoteEarly","remoteDmb","remoteDmbAddr"};
constexpr int modes=size(style);
template<int m,int n> __attribute__((noinline)) U receive(U*p,U*ready,U*ack,U start){
    U sum=0;
    for(U want=start+1;want<=start+steps;want++){
        U seen;
        asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        U token=seen;
        if constexpr(m>=6){
            asm volatile("ldr %0,[%1]":"=r"(token):"r"(p):"memory");
        }
        U delayed=token;
        asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n sub %0,%0,#%c1":"+r"(delayed):"i"(n):"memory");
        constexpr int kind=m%6;
        U base=U(ack),data=want;
        if constexpr(kind==0||kind==2||kind==3||kind==4){
            asm volatile("add %0,%1,%2,lsr #32":"=r"(data):"r"(want),"r"(delayed));
        }
        if constexpr(kind==1||kind==2||kind==5){
            asm volatile("add %0,%1,%2,lsr #32":"=r"(base):"r"(ack),"r"(delayed));
        }
        if constexpr(kind==3){
            asm volatile("add %0,%1,%2,lsr #32":"=r"(base):"r"(ack),"r"(seen));
        }
        if constexpr(kind>=4){
            asm volatile("dmb ish\nstr %0,[%1]"::"r"(data),"r"(base):"memory");
        }else asm volatile("stlr %0,[%1]"::"r"(data),"r"(base):"memory");
        sum+=token;
    }
    return sum;
}
using Fn=U(*)(U*,U*,U*,U);
template<std::size_t... I> constexpr auto all(std::index_sequence<I...>){
    return array<Fn,sizeof...(I)>{receive<I/ticks,delays[I%ticks]>...};
}
constexpr auto funcs=all(std::make_index_sequence<modes*ticks>{});
struct Sample{int trial,idx;double latency;};
int main(int argc,char**argv){
    int blocks=argc>1?std::atoi(argv[1]):10;
    unsigned seed=argc>2?std::atoi(argv[2]):354114;
    std::mt19937 rng(seed);
    std::vector<Sample> js;
    for(int trial=0;trial<blocks;trial++){
        size_t start=js.size();
        for(int j=0;j<modes*ticks;j++)js.push_back({trial,j,0});
        std::shuffle(js.begin()+start,js.end(),rng);
    }
    U* p=area+16*(rng()%48);
    U*ready=p+128,*ack=p+384;
    std::atomic_ref<U> a(*ack),s(*ready),data(*p);
    a.store(0,memory_order_relaxed);s.store(0,memory_order_relaxed);data.store(0,memory_order_relaxed);
    U checksum=0;
    U total=U(js.size())*steps;assert(total<(1ull<<30));
    std::thread consumer([&]{
        U z=0,x=0;
        for(const auto&j:js){
            int k=j.idx;
            x+=funcs[k](p,ready,ack,z);
            z+=steps;
        }
        checksum=x;
    });
    U z=0;
    for(auto &j:js){
        Clock::time_point start;
        for(U v=z+1;v<=z+steps;v++){
            while(a.load(memory_order_acquire)!=v-1){}
            if(v==z+warm+1)start=Clock::now();
            data.store(v,memory_order_relaxed);
            s.store(v,memory_order_release);
        }
        z+=steps;
        while(a.load(memory_order_acquire)!=z){}
        j.latency=std::chrono::duration<double,std::nano>(Clock::now()-start).count()/reps;
    }
    consumer.join();
    assert(checksum==total*(total+1)/2);
    puts("trial,mode,adds,ns");
    for(auto&j:js)printf("%d,%s,%d,%.5f\n",j.trial,style[j.idx/ticks],delays[j.idx%ticks],j.latency);
}
