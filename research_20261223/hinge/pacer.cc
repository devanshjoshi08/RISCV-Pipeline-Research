// A latency-bound request/response service. Each handler performs a fixed number
// of successor lookups, returns the last index and a sequence number in one word.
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
using I=uint32_t;
using Clock=chrono::steady_clock;
constexpr int warm=160,measure=1536,rounds=warm+measure;
constexpr int lens[]={12,24,36,44,48,56,64,80,96,128};
constexpr int tails[]={-1,16,24,36};
constexpr int policy[]={-5,-4,-3,-2,-1,0,12,16,20,24,28,32,36,40,44,48,56,64,72,80,96,112,128};

constexpr int nl=size(lens),nt=size(tails);
alignas(16384) static U page[2048];
static unsigned cpu(){U t;asm volatile("mrs %0, TPIDR_EL0":"=r"(t)::"memory");return t&0xfffff;}
template<int n> __attribute__((always_inline)) static inline I advance(I x,const I *tab){
    if constexpr(n>0)
        asm volatile(".rept %c2\n ldr %w0,[%1,%w0,uxtw #2]\n.endr":"+&r"(x):"r"(tab),"i"(n):"memory");
    return x;
}
template<int n,int tail> __attribute__((noinline)) static void server(U *req,U *resp,const I *tab,U first){
    atomic_ref<U> request(*req);
    for(U seq=first;seq<first+rounds;seq++){
        U token;
        do{token=request.load(memory_order_acquire);}while((token>>32)!=2*seq+1);
        constexpr int probed=tail<0?0:n-min(tail,n);
        I ix=advance<probed>(I(token),tab);
        auto ptr=resp;
        if constexpr(tail>=0||tail==-2){
            // Each intermediate state is a 32-bit table index. Force the ADD
            // to consume the physical value without changing the destination.
            asm volatile("add %0,%1,%2,lsr #32":"=r"(ptr):"r"(resp),"r"(U(ix)):"memory");
        }
        ix=advance<n-probed>(ix,tab);
        U reply=U(ix)|((2*seq+2)<<32);
        if constexpr(tail==-3)asm volatile("dmb ish":::"memory");
        atomic_ref<U>(*ptr).store(reply,memory_order_release);
    }
}
using Fn=void(*)(U*,U*,const I*,U);
template<size_t...J>constexpr auto tabulate(index_sequence<J...>){return array<Fn,sizeof...(J)>{server<lens[J/nt],tails[J%nt]>...};}
constexpr auto funcs=tabulate(make_index_sequence<nl*nt>{});
struct Job{
    int trial,layout,fn,policy;double hit=0,avg=0;
    double ns=0; unsigned r0=0,r1=0,s0=0,s1=0;
};
struct Expected{U sum;I last;};
int main(int argc,char **argv){
    assert(argc==4);
    unsigned seed=atoi(argv[1]),lg=atoi(argv[2]),trials=atoi(argv[3]);
    assert(lg>5&&lg<=21&&trials<=100);
    I count=I(1)<<lg,mask=count-1;
    mt19937 g(seed);
    vector<I> tab(count),idx(count),inverse(count);
    for(I i=0;i<count;i++)idx[i]=i;
    shuffle(idx.begin(),idx.end(),g);
    for(I i=0;i<count;i++){tab[idx[i]]=idx[(i+1)&mask];inverse[idx[i]]=i;}
    Expected check[nl];
    for(int j=0;j<nl;j++){
        I begin=0;U sum=0;
        for(int k=0;k<rounds;k++){
            I got=idx[(inverse[begin]+lens[j])&mask];
            sum+=got;begin=(got+41)&mask;
        }
        check[j]={sum,begin};
    }
    vector<Job> jobs;
    for(unsigned t=0;t<trials;t++){
        auto start=jobs.size();
        for(int layout=0;layout<1;layout++)for(int f=0;f<nl*nt;f++){
            if(tails[f%nt]>lens[f/nt])continue;
            for(int c:policy){
                if(tails[f%nt]!=-1&&c!=-1&&c!=-2)continue;
                jobs.push_back({int(t),layout,f,c});
            }
        }
        shuffle(jobs.begin()+start,jobs.end(),g);
    }
    U *req=page+(g()%48)*16;
    U *reply[2]={req+256,req};
    thread consumer([&]{
        U seq=0;
        for(auto &j:jobs){
            j.r0=cpu();
            funcs[j.fn](req,reply[j.layout],tab.data(),seq);
            j.r1=cpu();
            seq+=rounds;
        }
    });
    U seq=0;
    for(auto &j:jobs){
        atomic_ref<U> reqA(*req);
        I begin=0;U sum=0;Clock::time_point start;
        j.s0=cpu();
        int w=j.policy>=0?j.policy:28;
        int first=0,total=0;
        for(int k=0;k<rounds;k++,seq++){
            if(k==warm){first=total=0;start=Clock::now();}
            U message=((2*seq+1)<<32)|begin;
            reqA.store(message,memory_order_release);
            U word;
            auto ptr=reply[j.layout];
            if(j.policy>=0||j.policy==-2||j.policy==-3){
                U x=begin;
                if(j.policy!=-3)
                    asm volatile("dsb ish\n ldr %0,[%1]":"=r"(x):"r"(req):"memory");
                int count=w;
                if(w>0)asm volatile(
                    "1: mul %0,%0,%2\n mul %0,%0,%2\n"
                    "mul %0,%0,%2\n mul %0,%0,%2\n"
                    "subs %w1,%w1,#1\n b.ne 1b"
                    :"+&r"(x),"+&r"(count):"r"(U(214013)):"cc","memory");
                asm volatile("eor %0,%1,%2\n eor %0,%0,%2":"=&r"(ptr):"r"(ptr),"r"(x):"memory");
            }
            // Resolve all successive reads through the same opaque pointer.
            atomic_ref<U> response(*ptr);
            word=response.load(memory_order_acquire);
            bool hit=(word>>32)==2*seq+2;
            int gap=1;
            while((word>>32)!=2*seq+2){
                if(j.policy==-4)asm volatile("yield":::"memory");
                if(j.policy==-5){
                    int g=gap;gap=min(32,2*g);
                    asm volatile("1: subs %w0,%w0,#1\n b.ne 1b":"+r"(g)::"cc","memory");
                }
                word=response.load(memory_order_acquire);
            }
            first+=hit;total+=w;
            if(j.policy==-2||j.policy==-3)w=clamp(w+(hit?-1:5),1,160);
            sum+=I(word);begin=(I(word)+41)&mask;
        }
        j.hit=double(first)/measure;j.avg=double(total)/measure;
        j.ns=chrono::duration<double,nano>(Clock::now()-start).count()/measure;
        j.s1=cpu();
        auto ref=check[j.fn/nt];
        assert(sum==ref.sum&&begin==ref.last);
    }
    consumer.join();
    puts("seed,lg,trial,layout,steps,tail,policy,hit,avg,ns,r0,r1,s0,s1");
    for(auto &j:jobs)printf("%u,%u,%d,%d,%d,%d,%d,%.5f,%.5f,%.5f,%u,%u,%u,%u\n",seed,lg,j.trial,j.layout,lens[j.fn/nt],tails[j.fn%nt],j.policy,j.hit,j.avg,j.ns,j.r0,j.r1,j.s0,j.s1);
}
