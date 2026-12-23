// The observer never communicates back to the timed client or server.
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
alignas(16384) static U page[2048];
constexpr int warm=192,n=1024,steps=n+warm;
constexpr int deltas[]={0,16,32,64,160};
constexpr int lags[]={144,216,240,256,-216};
constexpr int deadline[]={0,480};
constexpr const char* hints[]={"nop","read","L1","L2","own"};
constexpr U masks[]={0x00,0x01,0x11,0x33,0x17,0xfe,0xff};
constexpr int nw=size(deltas),nh=size(hints);
static unsigned cpu(){U t;asm volatile("mrs %0, TPIDR_EL0":"=r"(t)::"memory");return t&0xfffff;}
template<int s> __attribute__((noinline)) void worker(U*req,U*ack,U base){
    constexpr int d=s<0?-s:s;
    for(U want=base+1;want<=base+steps;want++){
        U x;
        asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.ne 1b":"=&r"(x):"r"(req),"r"(want):"memory","cc");
        asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n sub %0,%0,#%c1":"+r"(x):"i"(d):"memory");
        U addr=U(ack);
        if constexpr(s<0)asm volatile("add %0,%1,%2,lsr #32":"=r"(addr):"r"(ack),"r"(x));
        asm volatile("stlr %0,[%1]"::"r"(x),"r"(addr):"memory");
    }
}
struct Obs{int count=0;unsigned c0=0,c1=0;};
template<int w,int hint> __attribute__((noinline)) U observer(U*gate,U*probe,U mask,U base,U prev,Obs& o){
    U nz=0;
    while(prev<base+steps){
        U v;
        asm volatile("1: ldapr %0,[%1]\n cmp %0,%2\n b.eq 1b":"=&r"(v):"r"(gate),"r"(prev):"cc","memory");
        U* dest;
        U x=v;
        asm volatile("and %0,%1,#7\n lsr %0,%2,%0\n tst %0,#1\n csel %0,%3,%4,ne"
            :"=&r"(dest):"r"(v),"r"(mask),"r"(probe+1),"r"(probe+8):"cc","memory");
        asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n add %0,%2,%0,lsr #32"
                     :"+&r"(x):"i"(w),"r"(dest):"memory");
        if constexpr(hint==0)asm volatile("nop"::"r"(x):"memory");
        if constexpr(hint==1){U y;asm volatile("ldr %0,[%1]":"=r"(y):"r"(x):"memory");nz|=y;}
        if constexpr(hint==2)asm volatile("prfm pldl1keep,[%0]"::"r"(x):"memory");
        if constexpr(hint==3)asm volatile("prfm pldl2keep,[%0]"::"r"(x):"memory");
        if constexpr(hint==4)asm volatile("prfm pstl1keep,[%0]"::"r"(x):"memory");
        prev=v;
        o.count+=v>base+warm&&v<=base+steps;
    }
    assert(nz==0);
    return prev;
}
struct Timing{double ns=0;unsigned a0=0,a1=0;
    unsigned hits[8]{},polls[8]{}; long long nanos[8]{};
};
template<int w,int stamp> __attribute__((noinline)) void client(U*req,U*gate,U*ack,U base,Timing& t){
    U last=base;Clock::time_point start;
    t.a0=cpu();Clock::time_point before;
    for(U k=base+1;k<=base+steps;k++){
        if(k==base+warm+1)before=start=Clock::now();
        U word=last+1;
        asm volatile("stlr %0,[%1]\n stlr %0,[%2]"::"r"(word),"r"(req),"r"(gate):"memory");
        U addr=U(ack);
        if constexpr(w){
            U x=last;
            asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n add %0,%2,%0,lsr #32"
                         :"+&r"(x):"i"(w),"r"(ack):"memory");
            addr=x;
        }
        U count=0;
        asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b"
                     :"=&r"(last),"+&r"(count):"r"(addr),"r"(word):"memory","cc");
        if(k>base+warm){
            int phase=k&7;
            if constexpr(stamp){
                auto curr=Clock::now();
                t.nanos[phase]+=chrono::duration_cast<chrono::nanoseconds>(curr-before).count();
                before=curr;
            }
            t.hits[phase]+=count==1;t.polls[phase]+=count;
        }
    }
    t.ns=chrono::duration<double,nano>(Clock::now()-start).count()/n;t.a1=cpu();
}
using W=void(*)(U*,U*,U);
using P=U(*)(U*,U*,U,U,U,Obs&);
using C=void(*)(U*,U*,U*,U,Timing&);
template<size_t...J>constexpr auto ws(index_sequence<J...>){return array<W,sizeof...(J)>{worker<lags[J]>...};}
template<size_t...J>constexpr auto ps(index_sequence<J...>){return array<P,sizeof...(J)>{observer<deltas[J%nw],J/nw>...};}
template<size_t...J>constexpr auto cs(index_sequence<J...>){return array<C,sizeof...(J)>{client<deadline[J%2],int(J/2)>...};}
constexpr auto handlers=ws(make_index_sequence<size(lags)>{});
constexpr auto observers=ps(make_index_sequence<nw*nh>{});
constexpr auto readers=cs(make_index_sequence<2*size(deadline)>{});
struct Job{int t,layout,w,p,c;};
struct Server{unsigned b0,b1;};
int main(int argc,char**argv){
    assert(argc==3);
    int trials=atoi(argv[1]);unsigned seed=atoi(argv[2]);
    mt19937 g(seed);vector<Job> jobs;
    for(int t=0;t<trials;t++){
        auto start=jobs.size();
        for(int c=0;c<int(readers.size());c++)for(int w=0;w<int(handlers.size());w++)
            for(int p=0;p<nw*nh;p++)for(int l=0;l<int(size(masks));l++)jobs.push_back({t,l,w,p,c});
        shuffle(jobs.begin()+start,jobs.end(),g);
    }
    assert(jobs.size()*steps<(1ull<<30));
    U*req=page+16*(g()%32),*gate=req+128,*ack=req+384;
    vector<Obs> o(jobs.size());vector<Server> b(jobs.size());vector<Timing>a(jobs.size());
    thread service([&]{
        for(size_t i=0;i<jobs.size();i++){
            b[i].b0=cpu();handlers[jobs[i].w](req,ack,i*steps);b[i].b1=cpu();
        }
    });
    thread watcher([&]{
        U prev=0;
        for(size_t i=0;i<jobs.size();i++){
            auto j=jobs[i];
            o[i].c0=cpu();prev=observers[j.p](gate,ack,masks[j.layout],i*steps,prev,o[i]);o[i].c1=cpu();
        }
        assert(prev==jobs.size()*steps);
    });
    for(size_t i=0;i<jobs.size();i++)readers[jobs[i].c](req,gate,ack,i*steps,a[i]);
    service.join();watcher.join();
    assert(*req==jobs.size()*steps&&*gate==*req&&*ack==*req);
    puts("trial,mask,lag,wait,op,poll,stamp,ns,coverage,a0,a1,b0,b1,c0,c1,h0,h1,h2,h3,h4,h5,h6,h7,p0,p1,p2,p3,p4,p5,p6,p7,t0,t1,t2,t3,t4,t5,t6,t7");
    constexpr int per=n/8;
    for(size_t i=0;i<jobs.size();i++){
        auto j=jobs[i];
        printf("%d,%d,%d,%d,%s,%d,%d,%.5f,%.5f,%u,%u,%u,%u,%u,%u",
            j.t,int(masks[j.layout]),lags[j.w],deltas[j.p%nw],hints[j.p/nw],deadline[j.c%2],j.c/2,a[i].ns,
            double(o[i].count)/n,a[i].a0,a[i].a1,b[i].b0,b[i].b1,o[i].c0,o[i].c1);
        for(auto value:a[i].hits)printf(",%.4f",value/double(per));
        for(auto value:a[i].polls)printf(",%.4f",value/double(per));
        for(auto value:a[i].nanos)printf(",%.4f",value/double(per));
        putchar('\n');
    }
}
