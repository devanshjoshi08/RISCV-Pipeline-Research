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
alignas(128) uint16_t tab[256][32];
alignas(128) B sym[256],hit[256],step[256][32];
Pool pools[4];
void dataset(){
 string words="alignas and auto bool break case catch char class const constexpr continue default do double else enum false float for if inline int long namespace new noexcept not nullptr operator or private public return short signed sizeof static struct switch template this throw true try unsigned using virtual void while";
 for(int i='a';i<='z';i++)sym[i]=i-'a'+1;
 for(int i='A';i<='Z';i++)sym[i]=27;
 for(int i='0';i<='9';i++)sym[i]=27;
 sym['_']=27;
 unordered_set<string> dict;int top=2;
 string w;istringstream in(words);
 while(in>>w){
    dict.insert(w);int s=0;
    for(auto c:w){auto&z=step[s][sym[B(c)]];if(!z){assert(top<256);z=top++;}s=z;}
    hit[s]=1;
 }
 for(int i=0;i<256;i++){
   tab[i][0]=hit[i]<<8;
   for(int k=1;k<32;k++){
      if(step[i][k]==0)step[i][k]=1;
      tab[i][k]=step[i][k];
   }
 }
 ifstream f("m5response.corpus");assert(f);
 for(int g=0;g<4;g++){
    auto&a=pools[g];int nonzero=0,sum=0;
    for(int i=0;i<(g?128:512);i++){
       string row;assert(getline(f,row));row.push_back('\n');
       a.lines.push_back({unsigned(a.data.size()),unsigned(row.size())});
       string t;unsigned expect=0;
       for(B c:row){
          a.data.push_back(c);
          if(sym[c])t+=char(c);
          else{expect+=dict.count(t);t.clear();}
       }
       nonzero+=expect>0;sum+=expect;a.answers.push_back(expect);
    }
    fprintf(stderr,"pool %d %zu %zu %d %d\n",g,a.lines.size(),a.data.size(),nonzero,sum);
 }
}
template<int engine> inline __attribute__((always_inline)) void scan(const B*q,unsigned n,unsigned&s,unsigned&sum){
 for(unsigned j=0;j<n;j++){
    unsigned c=sym[q[j]];
    if constexpr(engine==0){
       unsigned e=tab[s][c];sum+=e>>8;s=e&255;
    }else{
       if(c)s=step[s][c];
       else {sum+=hit[s];s=0;}
    }
 }
}
template<int engine,int cut,int mode> __attribute__((noinline)) void respond(U*req,U*resp,const Pool&a){
 atomic_ref<U> ready(*req);
 for(U i=1;i<=total;i++){
    U v;do{v=ready.load(memory_order_acquire);}while((v>>32)!=i);
    auto h=a.lines[uint32_t(v)];
    const B*q=a.data.data()+h.pos;
    unsigned s=0,sum=0;
    U ptr=reinterpret_cast<U>(resp);
    if constexpr(mode==0)scan<engine>(q,h.len,s,sum);
    else{
       unsigned k=h.len>cut?h.len-cut:0;
       scan<engine>(q,k,s,sum);
       U key=(U(sum)<<32)|s;
       if constexpr(mode==1)asm volatile(""::"r"(key):"memory");
       else{
          U src=mode==2?v:key;
          asm volatile("eor %x0,%x0,%x1\neor %x0,%x0,%x1":"+&r"(ptr):"r"(src),"r"(key):"memory");
       }
       scan<engine>(q+k,h.len-k,s,sum);
    }
    atomic_ref<U>(*reinterpret_cast<U*>(ptr)).store((i<<32)|sum,memory_order_release);
 }
}
using Fn=void(*)(U*,U*,const Pool&);
constexpr int cuts[]={12,20,28,36};constexpr int M=1+size(cuts)*3;
template<size_t...I> constexpr auto list(index_sequence<I...>){
 return array<Fn,sizeof...(I)>{respond<I/M,cuts[(I%M?I%M-1:0)/3],(I%M?1+(I%M-1)%3:0)>...};
}
constexpr auto fns=list(make_index_sequence<2*M>{});
struct Job{int group,fn,layout;};
constexpr int offsets[]={1,8,256};
int main(){
 dataset();mt19937 g(6156541);
 puts("trial,base,group,engine,mode,cut,layout,ns,tx0,tx1,rx0,rx1");
 for(int t=0;t<12;t++){
    int base=16*(g()%64);U*p=page+base;
    start=0;stop=0;
    vector<Job> jobs;for(int k=0;k<4;k++)for(int j=0;j<2*M;j++)for(int l:offsets)jobs.push_back({k,j,l});
    shuffle(jobs.begin(),jobs.end(),g);
    vector<unsigned> ids[4];U checks[4]{};
    for(int k=0;k<4;k++)for(int i=0;i<total;i++){
       unsigned id=g()%pools[k].lines.size();ids[k].push_back(id);checks[k]+=pools[k].answers[id];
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
        printf("%d,%d,%d,%d,%d,%d,%d,%.6f,%u,%u,%u,%u\n",t,base*8,j.group,j.fn/M,r?1+(r-1)%3:0,r?cuts[(r-1)/3]:0,j.layout,elapsed,c0,c1,rx[0],rx[1]);
    }
    peer.join();fflush(stdout);
 }
}

