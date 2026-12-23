#include <bit>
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
#include <fstream>
#include <unordered_set>
#include <sstream>
using namespace std;
using U=uint64_t;
using C=chrono::steady_clock;
static unsigned idbits(){U x;asm volatile("mrs %0, TPIDR_EL0":"=r"(x)::"memory");return x&0xfffffu;}
constexpr int warm=192,n=1536,total=warm+n;
alignas(16384) U page[2048];
alignas(128) atomic<U> start,stop;
alignas(128) unsigned rx[2];
using B=uint8_t;
struct Line{unsigned pos,len;};
struct Pool{vector<Line> lines;vector<B> data;vector<unsigned> answers;};

struct Pattern{
   U match[256]{},mask;int shift;
};
alignas(128) Pattern pat[8];Pool pools[4];
int distance_ref(const string&x,const string&y){
 int d[129]{};
 for(int j=0;j<=int(y.size());j++)d[j]=j;
 for(int i=0;i<int(x.size());i++){
    int old=d[0];d[0]++;
    for(int j=1;j<=int(y.size());j++){
       int t=d[j];d[j]=min({d[j]+1,d[j-1]+1,old+(x[i]!=y[j-1])});old=t;
    }
 }
 return d[y.size()];
}
template<int engine> inline __attribute__((always_inline)) void scan(const Pattern&p,const B*q,unsigned n,U&pos,U&neg,int&score){
 for(unsigned j=0;j<n;j++){
    U eq=p.match[q[j]],x=eq|neg;
    if constexpr(engine==2)eq=x;
    U d=(((eq&pos)+pos)^pos)|eq;
    U a=neg|~(d|pos),b=d&pos;
    if constexpr(engine==0)score+=int((a>>p.shift)&1)-int((b>>p.shift)&1);
    a=2*a+1;
    if constexpr(engine==2)x=d;
    pos=2*b|~(x|a);neg=a&x;
 }
}
template<int engine> int exact(const Pattern&p,const B*q,unsigned n){
 U pos=~U(0),neg=0;int score=p.shift+1;
 scan<engine>(p,q,n,pos,neg,score);
 if constexpr(engine!=0)score=int(n)+popcount(pos&p.mask)-popcount(neg&p.mask);
 return score;
}
void dataset(bool transfer){
 ifstream f(transfer?"m5myers_test.corpus":"m5response.corpus"),pfile(transfer?"m5myers_test.patterns":"m5myers.patterns");assert(f&&pfile);
 string patterns[8];
 for(int j=0;j<8;j++){
    auto&y=patterns[j];auto&p=pat[j];
    assert(getline(pfile,y));assert(y.size()>0&&y.size()<64);
    for(int k=0;k<int(y.size());k++)p.match[B(y[k])]|=U(1)<<k;
    p.shift=int(y.size())-1;p.mask=(U(1)<<y.size())-1;
 }
 for(int g=0;g<4;g++){
    auto&a=pools[g];
    for(int i=0;i<(g?128:512);i++){
       string row;assert(getline(f,row));
       a.lines.push_back({unsigned(a.data.size()),unsigned(row.size())});
       a.data.insert(a.data.end(),row.begin(),row.end());
       for(int j=0;j<8;j++){
          int v=distance_ref(row,patterns[j]);const auto&h=a.lines.back();
          auto*q=a.data.data()+h.pos;
          assert(exact<0>(pat[j],q,h.len)==v&&exact<1>(pat[j],q,h.len)==v&&exact<2>(pat[j],q,h.len)==v);
          a.answers.push_back(v);
       }
    }
 }
}
template<int engine,int cut,int mode> __attribute__((noinline)) void respond(U*req,U*resp,const Pool&a){
 atomic_ref<U> ready(*req);
 for(U i=1;i<=total;i++){
    U v;do{v=ready.load(memory_order_acquire);}while((v>>32)!=i);
    auto h=a.lines[uint32_t(v)>>3];const auto&p=pat[v&7];
    const B*q=a.data.data()+h.pos;
    U pos=~U(0),neg=0;int score=p.shift+1;
    U ptr=reinterpret_cast<U>(resp);
    if constexpr(mode==0)scan<engine>(p,q,h.len,pos,neg,score);
    else{
       unsigned remain=h.len%cut;
       if constexpr(mode>=2)if(h.len>=cut)remain+=cut;
       for(unsigned i=0;i<h.len-remain;i+=cut){
#pragma clang loop unroll(full)
          for(unsigned j=0;j<cut;j++)scan<engine>(p,q+i+j,1,pos,neg,score);
       }
       q+=h.len-remain;
       if constexpr(mode>=3){
          U key=pos^rotl(neg,1),src=mode==3?v:key;
          asm volatile("eor %x0,%x0,%x1\neor %x0,%x0,%x1":"+&r"(ptr):"r"(src),"r"(key):"memory");
       }
       if constexpr(mode>=2)if(remain>=cut){
#pragma clang loop unroll(full)
          for(unsigned j=0;j<cut;j++)scan<engine>(p,q+j,1,pos,neg,score);
          q+=cut;remain-=cut;
       }
       scan<engine>(p,q,remain,pos,neg,score);
    }
    if constexpr(engine!=0)score=int(h.len)+popcount(pos&p.mask)-popcount(neg&p.mask);
    unsigned sum=score;
    atomic_ref<U>(*reinterpret_cast<U*>(ptr)).store((i<<32)|sum,memory_order_release);
 }
}
using Fn=void(*)(U*,U*,const Pool&);
constexpr int cuts[]={4,8,16};constexpr int M=1+size(cuts)*4;
template<size_t...I> constexpr auto list(index_sequence<I...>){
 return array<Fn,sizeof...(I)>{respond<I/M,cuts[(I%M?I%M-1:0)/4],(I%M?1+(I%M-1)%4:0)>...};
}
constexpr auto fns=list(make_index_sequence<3*M>{});
struct Job{int group,fn,layout;};
constexpr int offsets[]={1,8,256};
int main(int argc,char**){
 dataset(argc>1);mt19937 g(argc>1?713181:435656);
 puts("trial,base,group,engine,mode,cut,layout,ns,tx0,tx1,rx0,rx1");
 for(int t=0;t<20;t++){
    int base=16*(g()%64);U*p=page+base;
    start=0;stop=0;
    vector<Job> jobs;for(int k=0;k<1;k++)for(int j=0;j<3*M;j++)for(int l:offsets)jobs.push_back({k,j,l});
    shuffle(jobs.begin(),jobs.end(),g);
    vector<unsigned> ids[4];U checks[4]{};
    for(int k=0;k<4;k++)for(int i=0;i<total;i++){
       unsigned id=g()%pools[k].answers.size();ids[k].push_back(id);checks[k]+=pools[k].answers[id];
    }
    thread peer([&]{
       U h=1;
       for(auto j:jobs){
          while(start.load(memory_order_acquire)!=h){}
          rx[0]=idbits();fns[j.fn](p,p+j.layout,pools[j.group]);rx[1]=idbits();
          stop.store(h++,memory_order_release);
       }
    });
    U h=1;
    for(auto j:jobs){
        p[0]=p[j.layout]=0;
        atomic_ref<U> ready(p[0]),ack(p[j.layout]);
        unsigned c0=idbits();start.store(h,memory_order_release);
        C::time_point begin;U checksum=0;
        auto words=ids[j.group].data();
        for(U i=1;i<=total;i++){
           U got;do{got=ack.load(memory_order_acquire);}while((got>>32)!=i-1);
           checksum+=uint32_t(got);
           if(i==warm+1)begin=C::now();
           ready.store((i<<32)|words[i-1],memory_order_release);
        }
        U got;do{got=ack.load(memory_order_acquire);}while((got>>32)!=total);
        checksum+=uint32_t(got);
        double elapsed=chrono::duration<double,nano>(C::now()-begin).count()/n;
        assert(checksum==checks[j.group]);
        unsigned c1=idbits();while(stop.load(memory_order_acquire)!=h){}
        h++;
        int r=j.fn%M;
        printf("%d,%d,%d,%d,%d,%d,%d,%.6f,%u,%u,%u,%u\n",t,base*8,j.group,j.fn/M,r?1+(r-1)%4:0,r?cuts[(r-1)/4]:0,j.layout,elapsed,c0,c1,rx[0],rx[1]);
    }
    peer.join();fflush(stdout);
 }
}

