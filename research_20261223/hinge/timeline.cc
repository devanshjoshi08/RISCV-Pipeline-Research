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
constexpr int delays[]={0,8,16,24,32,40,48,56,64,72,88,104,128,144,160,168,176,184,192,208,224,240,256};
constexpr int stages[]={0,8,24,40,56,64,80,112,144,176,208};
constexpr int npt=size(stages);
constexpr int ticks=size(delays);
constexpr const char *style[]={"local_0","local_8","local_24","local_40","local_56","local_64","local_80","local_112","local_144","local_176","local_208","remote_0","remote_8","remote_24","remote_40","remote_56","remote_64","remote_80","remote_112","remote_144","remote_176","remote_208"};
constexpr int modes=size(style);
template<int m,int n> __attribute__((noinline)) U receive(U*p,U*ready,U*ack,U start){
    U sum=0;
    for(U want=start+1;want<=start+steps;want++){
        U seen;
        asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        U token=seen;
        if constexpr(m>=npt){
            asm volatile("ldr %0,[%1]":"=r"(token):"r"(p):"memory");
        }
        U base,delayed=token;
        constexpr int a=stages[m%npt];
        asm volatile(".rept %c3\n add %0,%0,#1\n.endr\n"
                     "add %1,%2,%0,lsr #32\n"
                     ".rept %c4\n add %0,%0,#1\n.endr\n"
                     "sub %0,%0,#%c5\n"
                     "stlr %0,[%1]":"+&r"(delayed),"=&r"(base):"r"(ack),"i"(a),"i"(n),"i"(a+n):"memory");
        sum+=token;
    }
    return sum;
}
using Fn=U(*)(U*,U*,U*,U);
template<std::size_t... I> constexpr auto all(std::index_sequence<I...>){
    return array<Fn,sizeof...(I)>{receive<I/ticks,delays[I%ticks]>...};
}
constexpr auto funcs=all(std::make_index_sequence<modes*ticks>{});
static unsigned cpu(){U t;asm volatile("mrs %0, TPIDR_EL0":"=r"(t)::"memory");return t&0xfffff;}
struct Sample{int trial,idx;double latency;unsigned r0=0,r1=0,s0=0,s1=0;};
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
        for(auto&j:js){
            int k=j.idx;
            j.r0=cpu(); x+=funcs[k](p,ready,ack,z);j.r1=cpu();
            z+=steps;
        }
        checksum=x;
    });
    U z=0;
    for(auto &j:js){
        j.s0=cpu();Clock::time_point start;
        for(U v=z+1;v<=z+steps;v++){
            while(a.load(memory_order_acquire)!=v-1){}
            if(v==z+warm+1)start=Clock::now();
            data.store(v,memory_order_relaxed);
            s.store(v,memory_order_release);
        }
        z+=steps;
        while(a.load(memory_order_acquire)!=z){}
        j.latency=std::chrono::duration<double,std::nano>(Clock::now()-start).count()/reps;j.s1=cpu();
    }
    consumer.join();
    assert(checksum==total*(total+1)/2);
    puts("trial,mode,adds,ns,r0,r1,s0,s1");
    for(auto&j:js)printf("%d,%s,%d,%.5f,%u,%u,%u,%u\n",j.trial,style[j.idx/ticks],delays[j.idx%ticks],j.latency,j.r0,j.r1,j.s0,j.s1);
}
