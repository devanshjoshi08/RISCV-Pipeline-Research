// Legal handoff: only the sender writes data and ready. Only the receiver
// writes ack. All shared accesses are aligned native ARM64 instructions.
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
using std::memory_order_acquire;
using std::memory_order_release;
using std::memory_order_relaxed;
using std::array;
using Clock=std::chrono::steady_clock;
alignas(16384) static U area[4096];
constexpr int warm=256, reps=2304,steps=warm+reps;
constexpr int delays[]={0,32,48,56,60,64,68,72,80,96,128};
constexpr int ticks=std::size(delays);
constexpr const char *style[]={"acq","ldar","dmbld","sb","isb","csdb","forward","confirm","predict","ackdata","after","pollgap","poll4","relaxdep","tagged","sb_ackdata"};
constexpr int modes=std::size(style);
template<int m,int n>
__attribute__((noinline)) U receive(U*p,U*ready,U*ack,U start){
    U sum=0;
    for(U want=start+1;want<=start+steps;want++){
        U seen;
        if constexpr(m==6){
            asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.eq 2f\n b 1b\n2:" : "=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        }else if constexpr(m==11){
            asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n .rept 12\n nop\n .endr\n b.ne 1b" : "=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        }else if constexpr(m==12){
            asm volatile("1: .rept 3\n ldapr %0,[%1]\n cmp %0,%2\n b.eq 2f\n .endr\n ldapr %0,[%1]\n cmp %0,%2\n b.ne 1b\n2:" : "=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        }else if constexpr(m==1){
            asm volatile("1: ldar %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        }else if constexpr(m==2||m==13){
            asm volatile("1: ldr %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(seen):"r"(ready),"r"(want):"cc","memory");
            if constexpr(m==2)asm volatile("dmb ishld":::"memory");
        }else{
            asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(seen):"r"(ready),"r"(want):"cc","memory");
        }
        if constexpr(m==3||m==15)asm volatile("sb":::"memory");
        if constexpr(m==4)asm volatile("isb":::"memory");
        if constexpr(m==5)asm volatile("cmp %0,%1\n csel %0,%0,xzr,eq\n csdb":"+r"(seen):"r"(want):"memory","cc");
        if constexpr(m==7)asm volatile("ldapR %0,[%1]":"=r"(seen):"r"(ready):"memory");
        if constexpr(m==8)seen=want;
        // Keep the computation dependent on the fetched token. The computed
        // address is always p. In mode 13 the raw dependency provides order.
        U value;
        if constexpr(m==14){
            asm volatile(".rept %c3\n add %0,%0,#1\n .endr\n sub %0,%0,#%c3\n sub %0,%0,%2\n ldr %0,[%1,%0]"
              :"+&r"(seen):"r"(p),"r"(want),"i"(n):"memory");
            value=seen;
        }else{
            asm volatile(".rept %c3\n add %1,%1,#1\n .endr\n sub %1,%1,#%c3\n add %1,%2,%1,lsr #32\n ldr %0,[%1]"
              :"=r"(value),"+&r"(seen):"r"(p),"i"(n):"memory");
        }
        sum+=value;
        if constexpr(m==10)asm volatile("dmb ish":::"memory");
        U sig=want;
        if constexpr(m==9||m==15){
            // A physical dependency on the load without using its data to
            // decide whether to release the producer. All values fit 32 bits.
            asm volatile("add %0,%1,%2,lsr #32":"=r"(sig):"r"(want),"r"(value));
        }
        asm volatile("stlr %0,[%1]"::"r"(sig),"r"(ack):"memory");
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
