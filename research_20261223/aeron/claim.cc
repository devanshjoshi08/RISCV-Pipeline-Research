// Client hot paths on a short in-memory log. C never publishes to A or B during a cell.
#include "bridge.hh"
#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <thread>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
constexpr int warm=192,meas=1024,count_frames=warm+meas;
constexpr int delay[]={0};
extern "C" int64_t claim_frame(const Byte*,size_t,Supplier);
alignas(128) static atomic<U> generation;
alignas(128) static atomic<U> request;
alignas(128) static atomic<U> done[32];
static unsigned cpu(){U t;asm volatile("mrs %0, TPIDR_EL0":"=r"(t)::"memory");return t&0xfffff;}
static U read64(const Byte*p){U x;memcpy(&x,p,8);return x;}
struct Context{U sum=0,last=0,seq=0;int pick=0;};
struct Measurement{double ns;unsigned c0,c1;U sum,seq;};
struct Job{int t,stream,length,work,side,d,offset,write,extra;};
static U contents(U seq,U prev,U *b){
    U x=(seq<<32)|(prev&0xffffffff);
    b[0]=seq;b[1]=x;b[2]=seq*71+3;b[3]=prev&0xffffffff;
    b[4]=x^0x3475;b[5]=seq*7;b[6]=0;b[7]=x;
    return x;
}
static U combine(const Byte*buf,U reserved){
    U y=reserved;
    for(int i=0;i<8;i++)y+=read64(buf+8*i);
    return y;
}
static int64_t supplier(void*,Byte*frame,size_t){
    U x=read64(frame+32);
    asm volatile(".rept 200\n add %0,%0,#1\n.endr":"+r"(x));
    return int64_t(x);
}
static void first(void*ctx,const Byte*buf,size_t,Header*h){
    auto c=static_cast<Context*>(ctx);
    U extra;
    asm volatile("ldr %0,[%1]":"=r"(extra):"r"(buf+c->pick):"memory");
    c->last=combine(buf,get_reserved(h))+extra;c->sum+=c->last;c->seq+=read64(buf);
}
template<int d>static void follower(void*ctx,const Byte*buf,size_t,Header*){
    auto c=static_cast<Context*>(ctx);
    U seq=read64(buf),x=seq;
    auto pick=buf+c->pick;
    asm volatile(".rept %c1\n add %0,%0,#1\n.endr\n add %0,%2,%0,lsr #32"
        :"+&r"(x):"i"(d),"r"(pick):"memory");
    c->sum+=read64(reinterpret_cast<const Byte*>(x));c->seq+=seq;
}
template<size_t...J>constexpr auto handlers(index_sequence<J...>){return array<Callback,sizeof...(J)>{follower<delay[J]>...};}
constexpr auto functions=handlers(make_index_sequence<size(delay)>{});
static double elapsed(Clock::time_point t){return chrono::duration<double,nano>(Clock::now()-t).count()/meas;}
struct Check{U a=0,c=0;};
static Check oracle(int stream,int work){
    U b[12]{},prev=0;Check ans;
    for(U seq=1;seq<=count_frames;seq++){
        ans.c+=contents(seq,stream?0:prev,b);
        prev=combine((const Byte*)b,work?seq+200:0);
        ans.a+=prev;
    }
    return ans;
}
int main(int argc,char **argv){
    assert(argc>=3);unsigned seed=atoi(argv[1]),trials=atoi(argv[2]);
    mt19937 rng(seed);
    Check expect[2][2]={{oracle(0,0),oracle(0,1)},{oracle(1,0),oracle(1,1)}};
    vector<Job> jobs;
    for(unsigned t=0;t<trials;t++){
        auto start=jobs.size();
        for(int stream:{0,1})for(int work:{0,1})for(int off=0;off<8;off++)
        for(int wr:{-1,48,64})for(int rd:{48,64,88})
            jobs.push_back({int(t),stream,96,work,0,0,int((seed+t*17)%48)*256+32*off,wr,rd});
        shuffle(jobs.begin()+start,jobs.end(),rng);
    }
    vector<Measurement> ma(jobs.size()),mc(jobs.size()),mb(jobs.size());
    vector<double> all(jobs.size());
    auto reader=[&](int id){
        for(size_t j=0;j<jobs.size();j++){
            while(generation.load(memory_order_acquire)!=j+1){}
            auto z=jobs[j];Context c;c.pick=id?z.side:z.extra;
            auto &m=(id?mc:ma)[j];
            auto handler=id?functions[z.d]:first;
            if(!id||z.side){
                m.c0=cpu();
                Clock::time_point start;
                for(U seq=1;seq<=count_frames;seq++){
                    if(seq==warm+1)start=Clock::now();
                    if(!id&&!z.stream)request.store((seq<<32)|(c.last&0xffffffff),memory_order_release);
                    int r;
                    do{r=poll_one(id,handler,&c);}while(r==0);
                    assert(r==1);
                }
                m.ns=elapsed(start);m.c1=cpu();m.sum=c.sum;m.seq=c.seq;
            }
            done[id*16].store(j+1,memory_order_release);
        }
    };
    thread a(reader,0);
    for(size_t j=0;j<jobs.size();j++){
        auto z=jobs[j];int stride=z.length==64?96:128;
        prepare_log(z.offset,stride*count_frames);
        request.store(0,memory_order_relaxed);
        alignas(128) U b[12]{};
        auto &m=mb[j];m.c0=cpu();
        auto start=Clock::now(),wall=start;
        generation.store(j+1,memory_order_release);
        Supplier f=z.work?supplier:nullptr;
        for(U seq=1;seq<=count_frames;seq++){
            if(seq==warm+1)start=Clock::now();
            U msg=0;
            if(!z.stream){
                do{msg=request.load(memory_order_acquire);}while(msg>>32!=seq);
            }
            contents(seq,msg,b);
            int64_t pos=z.write<0?offer_frame((const Byte*)b,z.length,f,nullptr):claim_frame((const Byte*)b,z.write,f);
            assert(pos==int64_t(z.offset+seq*stride));
        }
        m.ns=elapsed(start);m.c1=cpu();
        for(int k:{0})while(done[k].load(memory_order_acquire)!=j+1){}
        all[j]=chrono::duration<double,nano>(Clock::now()-wall).count()/count_frames;
        verify_log(z.offset+stride*count_frames,z.side?2:1);
        auto target=expect[z.stream][z.work];
        U seqsum=U(count_frames)*(count_frames+1)/2;
        assert(ma[j].sum==target.a&&ma[j].seq==seqsum);
        if(z.side)assert(mc[j].sum==target.c&&mc[j].seq==seqsum);
    }
    a.join();
    puts("trial,stream,payload,work,writer,reader,offset,first_ns,second_ns,pub_ns,all_ns,a0,a1,b0,b1,c0,c1");
    for(size_t j=0;j<jobs.size();j++){
        auto z=jobs[j];auto x=ma[j],y=mc[j],b=mb[j];
        printf("%d,%d,%d,%d,%d,%d,%d,%.5f,%.5f,%.5f,%.5f,%u,%u,%u,%u,%u,%u\n",
            z.t,z.stream,z.length,z.work,z.write,z.extra,z.offset,x.ns,y.ns,b.ns,all[j],x.c0,x.c1,b.c0,b.c1,y.c0,y.c1);
    }
}
