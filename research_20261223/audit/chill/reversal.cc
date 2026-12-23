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
constexpr int warm=256,measure=1536,rounds=warm+measure;
constexpr int lens[]={24,44,56,112};
constexpr int tails[]={-1};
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

struct Traffic{I mask,offset,kind;};
constexpr int patterns=6;
const char* pname[]={"small","large","slowblock","fastblock","coin","rare"};
const char* cname[]={"plain","yield","exp","wfe","blind","class","blindDSB","classDSB","plainMonitor","sham","fixed","freeze","prior","oracleGrid","m6","m3","m1","p1","p3","p6"};
constexpr int nc=size(cname);
constexpr int nominal[nl][2]={{29,37},{34,52},{38,61},{56,103}};
int chosen[nl][2];
struct Job{
    int trial,pat,fn,method;
    double ns=0,hit=0,wait=0; unsigned r0=0,r1=0,s0=0,s1=0;
};
struct Expected{U sum;I last;};
template<int c> __attribute__((noinline)) void client(U*req,U*resp,const Traffic *events,U seq,Expected expected,Job &j){
    atomic_ref<U> request(*req),response(*resp);
    I next=0;
    U sum=0;
    int w[]={28,28};
    int seen[2]={0,0},batch[2]={0,0};
    if constexpr(c==10){
        constexpr int delta[]={0,0,0,0,-6,-3,-1,1,3,6};
        for(int b=0;b<2;b++){
            w[b]=j.method==13?chosen[j.fn][b]:nominal[j.fn][b]+delta[j.method-10];
        }
    }
    if constexpr(c==11)for(int b=0;b<2;b++)w[b]=nominal[j.fn][b];
    int total=0,first=0;
    Clock::time_point start;
    j.s0=cpu();
    for(int k=0;k<rounds;k++,seq++){
        if(k==warm){first=total=0;start=Clock::now();}
        auto e=events[k];
        I begin=e.offset+(next&e.mask);
        request.store(((2*seq+1)<<32)|begin,memory_order_release);
        U word;
        U expectedtag=2*seq+2;
        if constexpr(c==3){
            // Arm monitor path. A write racing the check can set an event.
            asm volatile("sevl\n1: wfe\n ldaxr %0,[%1]\n cmp %2,%0,lsr #32\n b.ne 1b\n clrex"
              :"=&r"(word):"r"(resp),"r"(expectedtag):"cc","memory");
        }else if constexpr(c<3){
            if constexpr(c==0){
                do{word=response.load(memory_order_acquire);}while(word>>32!=expectedtag);
            }else{
                int gap=1;
                while(((word=response.load(memory_order_acquire))>>32)!=expectedtag){
                    if constexpr(c==1)asm volatile("yield":::"memory");
                    if constexpr(c==2){
                        int g=gap;gap=min(32,2*gap);
                        asm volatile("1: subs %w0,%w0,#1\n b.ne 1b":"+r"(g)::"cc","memory");
                    }
                }
            }
        }else{
            unsigned index=(c==5||c==7||c==10||c==11)?e.kind:(c==9?(k&1):0);
            if constexpr(c==12)index=events[k?k-1:0].kind;
            int delay=w[index];
            U *ptr=resp;
            if constexpr(c!=8){
                U x=begin;
                if constexpr(c==6||c==7)
                    asm volatile("dsb ish\n ldr %0,[%1]":"=r"(x):"r"(req):"memory");
                int count=delay;
                asm volatile(
                    "1: mul %0,%0,%2\n mul %0,%0,%2\n"
                    "mul %0,%0,%2\n mul %0,%0,%2\n"
                    "subs %w1,%w1,#1\n b.ne 1b"
                    :"+&r"(x),"+&r"(count):"r"(U(214013)):"cc","memory");
                asm volatile("eor %0,%1,%2\n eor %0,%0,%2":"=&r"(ptr):"r"(ptr),"r"(x):"memory");
            }
            atomic_ref<U> ack(*ptr);
            word=ack.load(memory_order_acquire);
            bool hit=word>>32==expectedtag;
            while(word>>32!=expectedtag)word=ack.load(memory_order_acquire);
            first+=hit;total+=delay;
            if constexpr(c==11){
                if(k<warm){
                    if(k>=warm/2){batch[index]+=delay;seen[index]++;}
                    w[index]=clamp(delay+(hit?-1:5),1,160);
                    if(k==warm-1)for(int b=0;b<2;b++)if(seen[b])w[b]=(batch[b]+seen[b]/2)/seen[b];
                }
            }else if constexpr(c!=10)w[index]=clamp(delay+(hit?-1:5),1,160);
        }
        sum+=I(word);next=I(word)+41;
    }
    j.ns=chrono::duration<double,nano>(Clock::now()-start).count()/measure;
    j.s1=cpu();
    j.hit=double(first)/measure;j.wait=double(total)/measure;
    assert(sum==expected.sum&&next==expected.last);
}
using Client=void(*)(U*,U*,const Traffic*,U,Expected,Job&);
template<size_t...J>constexpr auto clients(index_sequence<J...>){return array<Client,sizeof...(J)>{client<J>...};}
constexpr auto calls=clients(make_index_sequence<nc>{});
int main(int argc,char **argv){
    assert(argc==3||argc==11);
    for(int j=0;j<nl;j++)for(int b=0;b<2;b++){
        int d=argc==11?atoi(argv[3+2*j+b]):nominal[j][b];
        assert(d>0&&d<160);chosen[j][b]=d;
    }
    unsigned seed=atoi(argv[1]),trials=atoi(argv[2]);
    assert(trials<=32);
    constexpr int small=4096,large=65536;
    mt19937 g(seed);
    vector<I> tab(small+large),inverse(tab.size()),values(tab.size());
    for(auto [offset,n]:{pair{0,small},pair{small,large}}){
        auto it=values.begin()+offset;
        for(int i=0;i<n;i++)it[i]=i+offset;
        shuffle(it,it+n,g);
        for(int i=0;i<n;i++){tab[it[i]]=it[(i+1)%n];inverse[it[i]]=i;}
    }
    vector<array<vector<Traffic>,patterns>> traffic(trials);
    vector<array<array<Expected,nl>,patterns>> allgood(trials);
    for(unsigned trial=0;trial<trials;trial++){
    auto &pat=traffic[trial];
    for(int r=0;r<patterns;r++)
        for(int k=0;k<rounds;k++){
            bool big[]={false,true, bool((k/192)&1),bool((k/12)&1),bool(g()&1),g()%10==0};
            pat[r].push_back(big[r]?Traffic{large-1,small,1}:Traffic{small-1,0,0});
            if(k>=warm+measure/2)pat[r].back().kind ^= 1;
        }
    auto &correct=allgood[trial];
    for(int r=0;r<patterns;r++)for(int j=0;j<nl;j++){
        I next=0;U sum=0;
        for(auto e:pat[r]){
            I begin=e.offset+(next&e.mask);
            I got=values[e.offset+((inverse[begin]+lens[j])&e.mask)];
            next=got+41;sum+=got;
        }
        correct[r][j]={sum,next};
    }
    }
    vector<Job> jobs;
    for(unsigned t=0;t<trials;t++){
        auto start=jobs.size();
        for(int r=0;r<patterns;r++)for(int f=0;f<nl*nt;f++){
            if(tails[f%nt]>lens[f/nt])continue;
            for(int c=0;c<nc;c++){
                if(argc==3){if(r>1||c<10||c==11||c==12||c==13)continue;}
                else if(r<2||c>=14||c==6||c==8)continue;
                jobs.push_back({int(t),r,f,c});
            }
        }
        shuffle(jobs.begin()+start,jobs.end(),g);
    }
    U *req=page+(g()%48)*16,*resp=req+256;
    thread consumer([&]{
        U seq=0;
        for(auto &j:jobs){
            j.r0=cpu();
            funcs[j.fn](req,resp,tab.data(),seq);
            j.r1=cpu();
            seq+=rounds;
        }
    });
    U seq=0;
    for(auto &j:jobs){
        calls[j.method>=13?10:j.method](req,resp,traffic[j.trial][j.pat].data(),seq,allgood[j.trial][j.pat][j.fn/nt],j);
        seq+=rounds;
    }
    consumer.join();
    puts("seed,trial,pattern,steps,tail,method,ns,hit,wait,r0,r1,s0,s1");
    for(auto &j:jobs)
       printf("%u,%d,%s,%d,%d,%s,%.5f,%.5f,%.5f,%u,%u,%u,%u\n",seed,j.trial,pname[j.pat],lens[j.fn/nt],tails[j.fn%nt],cname[j.method],j.ns,j.hit,j.wait,j.r0,j.r1,j.s0,j.s1);
}
