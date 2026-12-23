#include <algorithm>
#include <array>
#include <arm_neon.h>
#include <atomic>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <cstring>
#include <iostream>
#include <new>
#include <random>
#include <thread>
#include <vector>
using namespace std;
using U=uint64_t;
static U ns(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t;if(clock_gettime(id,&t))abort();return U(t.tv_sec)*1000000000+t.tv_nsec;}
struct alignas(128) Gate{atomic<U> n{0};};
struct Frame{
 atomic<int32_t> length;
 uint32_t type;
 U seq,tag,res;
 U bytes[12];
};
static_assert(sizeof(Frame)==128&&offsetof(Frame,bytes)==32&&offsetof(Frame,res)==24);
struct Case{int rep,phase,hint,pace,delay,negative;};
struct alignas(128) Time{U elapsed,cpu,check;};
constexpr int warm=192,measured=1024,n=warm+measured;
static U sum(const Frame*f){
 uint64x2_t a,b,c,d;
 asm volatile("ldp %q0,%q1,[%4,#32]\n ldp %q2,%q3,[%4,#64]":"=w"(a),"=w"(b),"=w"(c),"=w"(d):"r"(f):"memory");
 return vaddvq_u64(a+b+c+d)+f->res;
}
static U work(U s,int delay){
 if(delay)asm volatile(".rept 200\n add %0,%0,#1\n .endr":"+r"(s)::"memory");
 return s;
}
int main(int argc,char**argv){
 int rep=argc>1?atoi(argv[1]):13;
 mt19937 mt(argc>2?atoi(argv[2]):7812);
 vector<Case> trials;
 for(int j=0;j<rep;j++){
   size_t at=trials.size();
   for(int phase:{0,32,64,96})for(int pace:{0,1})for(int delay:{0,200})for(int hint:{0,1,2,3,4})for(int negative:{1,0}){
      if(!negative&&hint)continue;
      trials.push_back({j,phase,hint,pace,delay,negative});
   }
   shuffle(trials.begin()+at,trials.end(),mt);
 }
 alignas(128) U source[12];for(U j=0;j<12;j++)source[j]=j+85371;
 void* mem=nullptr;if(posix_memalign(&mem,16384,524288))abort();
 Gate start,ack,stop;
#ifdef ZERO_B
 Gate initialized;
#endif
 vector<Time> a(trials.size()),b(trials.size());
 Frame* records=nullptr;
 auto publisher=thread([&]{
   for(size_t j=0;j<trials.size();j++){
      while(start.n.load(memory_order_acquire)!=j+1){}
      auto c=trials[j];U cpu=0,digest=0;
#ifdef ZERO_B
      for(int i=0;i<n;i++){records[i].length.store(0,memory_order_relaxed);memset(records[i].bytes,0,sizeof(records[i].bytes));}
      initialized.n.store(j+1,memory_order_release);
#endif
      for(int i=0;i<n;i++){
         auto f=records+i;
         if(i==warm)cpu=ns(CLOCK_THREAD_CPUTIME_ID);
         U v=0;
         if(c.pace){do{v=ack.n.load(memory_order_acquire);}while((v>>32)!=unsigned(i+1));}
         if(c.negative)f->length.store(-128,memory_order_release);
         #ifdef PUB
         asm volatile("dmb ishst":::"memory");
#endif
         f->type=131075;f->seq=i;f->tag=v;
         memcpy(f->bytes,source,96);f->bytes[0]=source[0]+i;
         #ifdef TOKEN
         f->res=work(c.pace?source[0]+(v>>32)-1:f->bytes[0],c.delay);
#else
         f->res=work(f->bytes[0],c.delay);
#endif
         f->length.store(128,memory_order_release);
         digest+=uint32_t(v);
      }
      b[j]={0,ns(CLOCK_THREAD_CPUTIME_ID)-cpu,digest};
      stop.n.store(j+1,memory_order_release);
   }
 });
 for(size_t j=0;j<trials.size();j++){
   auto c=trials[j];U t=0,cpu=0,digest=0,x=0;
   memset(mem,0,524288);
   records=new(static_cast<unsigned char*>(mem)+c.phase)Frame[n]();
   ack.n.store(0,memory_order_relaxed);
   start.n.store(j+1,memory_order_release);
#ifdef ZERO_B
   while(initialized.n.load(memory_order_acquire)!=j+1){}
#endif
   for(int i=0;i<n;i++){
      auto f=records+i;
      if(i==warm){cpu=ns(CLOCK_THREAD_CPUTIME_ID);t=ns();}
      if(c.pace)ack.n.store((U(i+1)<<32)|uint32_t(x),memory_order_release);
      if(c.hint==1)asm volatile("prfm pldl1keep,[%0,#88]"::"r"(f):"memory");
      if(c.hint==2)asm volatile("prfm pldl1keep,[%0]"::"r"(f):"memory");
      int reserve;
      do{reserve=f->length.load(memory_order_acquire);}while(reserve<=0);
#ifdef DEP
      asm volatile("and %w1,%w1,#7\n add %0,%0,%x1":"+r"(f),"+r"(reserve)::"memory");
#endif
#ifdef FENCE
      asm volatile("dmb ishld":::"memory");
#endif
      if(c.hint==3)asm volatile("prfm pldl1keep,[%0,#88]"::"r"(f):"memory");
      if(c.hint==4)asm volatile("prfm pldl1keep,[%0,#32]"::"r"(f):"memory");
      x=sum(f);digest+=x;
   }
   a[j]={ns()-t,ns(CLOCK_THREAD_CPUTIME_ID)-cpu,digest};
   while(stop.n.load(memory_order_acquire)!=j+1){}
   auto ref=[&](U count){return count*(9*source[0]+28+unsigned(c.delay))+count*(count-1);};
   if(digest!=ref(n)||b[j].check!=(c.pace?ref(n-1):0))abort();
 }
 publisher.join();free(mem);
 cout<<"rep,phase,hint,pace,delay,negative,n,time,cpuA,cpuB,digest\n";
 for(size_t j=0;j<trials.size();j++){
   auto c=trials[j];
   cout<<c.rep<<","<<c.phase<<","<<c.hint<<","<<c.pace<<","<<c.delay<<","<<c.negative<<","<<measured<<","<<a[j].elapsed<<","<<a[j].cpu<<","<<b[j].cpu<<","<<a[j].check<<"\n";
 }
}
