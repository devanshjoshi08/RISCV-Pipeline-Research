// M5 independent timing control. One persistent pair per shuffled sweep.
// Every message uses a fresh low-32-bit token. Ring positions are signaled only
// in high marker bits and are never predicted from the polling loop index.
#include <array>
#include <thread>
#include <atomic>
#include <chrono>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <random>
#include <algorithm>
#include <vector>
using namespace std;
using U=uint64_t;
using Clock=chrono::steady_clock;
alignas(16384) U rows[2048];
constexpr int warm=192,N=2048;
constexpr int waits[]={0,16,32,48,56,60,64,68,72,80,96,112,128};
constexpr int nw=sizeof(waits)/sizeof(*waits),nm=16;
constexpr int where(int m){
  if(m==1)return 15;
  if(m==2)return 71;
  if(m==15)return 1024+7;
  if(m>=12)return 512+7;
  return 7;
}
template<int m,int n> __attribute__((noinline)) U consume(U*p,atomic_ref<U> ready,atomic_ref<U> ack,U b){
 U sum=0;
 for(U i=1;i<=warm+N;i++){
    U seen,dep;
    do{
       seen=ready.load(memory_order_acquire);
       asm volatile("mov %x0,%x1":"=r"(dep):"r"(seen));
    }while(uint32_t(seen)!=uint32_t(b+i));
    if constexpr(m==6||m==7){
       U value;
       if constexpr(m==6)asm volatile("ldr %x0,[%1]":"=r"(value):"r"(p):"memory");
       else asm volatile("add %x0,%x1,%x2,lsr #32\nldr %x0,[%x0]":"=r"(value):"r"(p),"r"(dep):"memory");
       sum+=value;
       dep=value-7+b;
    }
    if constexpr(m==8)asm volatile("prfm pldl1keep,[%0]"::"r"(p):"memory");
    if constexpr(m==9)asm volatile("ldr xzr,[%0]"::"r"(p):"memory");
    asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(dep):"i"(n):"memory");
    if constexpr(m>=4&&m<=7){
       ack.store(dep,memory_order_release);
    }else{
       U value,addr;
       if constexpr(m>=12){
          asm volatile("lsr %x0,%x1,#32":"=r"(addr):"r"(dep):"memory");
          asm volatile("ldr %x0,[%1]":"=r"(value):"r"(p+16*addr):"memory");
       }else{
          asm volatile("add %x0,%x1,%x2,lsr #32":"=r"(addr):"r"(p),"r"(dep):"memory");
          if constexpr(m==11)value=atomic_ref<U>(*reinterpret_cast<U*>(addr)).load(memory_order_relaxed);
          else asm volatile("ldr %x0,[%1]":"=r"(value):"r"(addr):"memory");
       }
       sum+=value;
       ack.store(i+b,memory_order_release);
    }
 }
 return sum;
}
using Fn=U(*)(U*,atomic_ref<U>,atomic_ref<U>,U);
template<size_t... I> constexpr auto all(index_sequence<I...>){return array<Fn,sizeof...(I)>{consume<I/nw,waits[I%nw]>...};}
constexpr auto run=all(make_index_sequence<nm*nw>{});
struct Job{int mode,n;};
void bench(int trial,int base,mt19937&g){
 atomic_ref<U> ready(rows[base+128]),ack(rows[base+384]);ready.store(0);ack.store(0);
 rows[base+15]=rows[base+71]=123;
 for(int j=0;j<32;j++)rows[base+1024+16*j+7]=123;
 vector<Job> jobs;for(int m=0;m<nm;m++)for(int k=0;k<nw;k++)jobs.push_back({m,k});
 shuffle(jobs.begin(),jobs.end(),g);
 vector<double> out;out.reserve(jobs.size());
 thread peer([&]{
   U b=0,v=U(N+warm)*(N+warm+1)/2;
   for(auto q:jobs){
     int m=q.mode;
     U*addr=rows+base+(m==11?128:where(m));
     U got=run[m*nw+q.n](addr,ready,ack,b);
     U expected=(m==4||m==5)?0:
        (m==1||m==2||m==3||m==10||m==15)?123*(N+warm):
        (m==11)?v+b*(N+warm):v+7*(N+warm);
     assert(got==expected);
     b+=N+warm;
   }
 });
 Clock::time_point time;U b=0;
 for(auto q:jobs){
  int m=q.mode;
  if(m==3)rows[base+7]=123;
  uint32_t lcg=7013+trial;
  U*start=rows+base+(m>=12?512:0);
  for(U i=1;i<=warm+N;i++){
    while(ack.load(memory_order_acquire)!=i+b-1){}
    if(i==warm+1)time=Clock::now();
    lcg=lcg*1664525u+1013904223u;
    U slot=m==12?lcg>>29:m==13||m==15?lcg>>27:0;
    U y=m==10?116:i;
    if(m!=3&&m!=4){
       U*p=start+16*slot;
       asm volatile("stp %x1,%x2,[%0]\nstp %x3,%x4,[%0,#16]\nstp %x5,%x6,[%0,#32]\nstp %x7,%x8,[%0,#48]"::"r"(p),"r"(y),"r"(y+1),"r"(y+2),"r"(y+3),"r"(y+4),"r"(y+5),"r"(y+6),"r"(y+7):"memory");
    }
    ready.store((slot<<32)|(b+i),memory_order_release);
  }
  b+=N+warm;
  while(ack.load(memory_order_acquire)!=b){}
  out.push_back(chrono::duration<double,nano>(Clock::now()-time).count()/N);
 }
 peer.join();
 int j=0;for(auto q:jobs)printf("%d,%d,%d,%d,%.6f\n",trial,8*base,q.mode,waits[q.n],out[j++]);
}
int main(){
 mt19937 g(127907);
 puts("trial,base,kind,adds,ns");
 for(int t=0;t<12;t++){bench(t,16*(g()%32),g);fflush(stdout);}
}

