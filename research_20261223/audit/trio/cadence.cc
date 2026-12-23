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
using R=atomic_ref<U>;
using Clock=chrono::steady_clock;
struct alignas(16384) Page{U words[2048]{};};
static Page room[4];
constexpr int steps=1280,warm=256,n=steps-warm;
constexpr int lag[]={0,5,10,48,64,80};
constexpr const char* ops[]={"nop","load","pld1","pld2","pst1"};
constexpr int offsets[]={1,8};
constexpr int clients[]={1,3,5,7,9,11,13,17,19};
constexpr int servers[]={0,2,3};
constexpr int L=size(lag),O=size(ops);
struct Log{unsigned a=0,b=0;int total=0;double ns=0;};
struct Case{int trial,probe,offset,writer,reader;};
struct Lines{U *req,*go,*payload,*done;};
static inline unsigned tag(){U x;asm volatile("mrs %0,TPIDR_EL0":"=r"(x)::"memory");return x&0xfffff;}
static_assert([]{ U v=1; for(int i=0;i<8;i++)v*=U(0x2000000000000001ULL); return v==1; }());
template<int count> __attribute__((always_inline)) inline U muls(U v){
 if constexpr(count>0)asm volatile(".rept %c1\n mul %0,%0,%2\n.endr":"+&r"(v):"i"(count),"r"(U(0x2000000000000001ULL)):"memory");
 return v;
}
template<int count> __attribute__((always_inline)) inline U adds(U v){
 if constexpr(count>0)asm volatile(".rept %c1\n add %0,%0,#3\n.endr\n sub %0,%0,#%c2":"+r"(v):"i"(count),"i"(count*3):"memory");
 return v;
}
static inline U* route(U* p,U v){
 U a=U(p);asm volatile("eor %0,%0,%1\n eor %0,%0,%1":"+&r"(a):"r"(v):"memory");
 return reinterpret_cast<U*>(a);
}
// Writer 0 has early address, writer 1 uses a different dependent ALU
// chain. Writer 2 deliberately waits for data before forming the address.
template<int kind,bool fence> __attribute__((noinline)) void worker(Lines s,U start){
 for(int i=1;i<=steps;i++){
  U req;
  while((req=R(*s.req).load(memory_order_acquire))!=start+i){}
  U value=kind==1?muls<72>(req):(kind==3?adds<240>(req):adds<216>(req));
  auto p=s.payload;
  if constexpr(kind==2)p=route(p,value);
  R(*p).store(value,memory_order_release);
  if constexpr(fence)R(*s.done).store(req,memory_order_release);
 }
}
template<int count,int method> __attribute__((noinline)) U observer(U*gate,U*neighbor,U start,U prev,Log& l){
 U acc=0;int seen=0;
 while(prev<start+steps){
  U stamp;
  while((stamp=R(*gate).load(memory_order_acquire))==prev){}
  prev=stamp;
  if(stamp>start+steps)break;
  U* p=route(neighbor,muls<count>(stamp));
  if constexpr(method==0)asm volatile("nop"::"r"(p):"memory");
  if constexpr(method==1){U y;asm volatile("ldr %0,[%1]":"=r"(y):"r"(p):"memory");acc|=y;}
  if constexpr(method==2)asm volatile("prfm pldl1keep,[%0]"::"r"(p):"memory");
  if constexpr(method==3)asm volatile("prfm pldl2keep,[%0]"::"r"(p):"memory");
  if constexpr(method==4)asm volatile("prfm pstl1keep,[%0]"::"r"(p):"memory");
  seen+=stamp>start+warm;
 }
 assert(acc==0);
 l.total=seen;return prev;
}
template<int variant> __attribute__((noinline)) void reader(Lines p,U start,Log& l){
 // 0/1 poll payload. 2/3 poll separate DONE. 4/5 poll DONE and
 // consume payload once. In each pair odd means delayed.
 constexpr int which=(variant/2)%3;
 U last=start,checksum=0;int first=0;
 Clock::time_point t;
 for(int i=0;i<steps;i++){
  if(i==warm){first=0;t=Clock::now();}
  U seq=last+1;
  R(*p.req).store(seq,memory_order_release);
  R(*p.go).store(seq,memory_order_release);
  U* ack=which?p.done:p.payload;
  if constexpr(variant&1){
   U x=last;
   asm volatile(".rept 480\n add %0,%0,#1\n.endr\n add %0,%1,%0,lsr #32":"+&r"(x):"r"(ack):"memory");
   ack=reinterpret_cast<U*>(x);
  }
  U now;
  if constexpr(variant<6) {
   now=R(*ack).load(memory_order_acquire);first+=now==seq;
   while(now!=seq)now=R(*ack).load(memory_order_acquire);
  } else if constexpr (variant==13) {
   now=R(*ack).load(memory_order_acquire);first+=now==seq;
   while(now!=seq)now=R(*ack).load(memory_order_acquire);
   asm volatile("" : "+r"(now));    // negative control, may still reuse seq
  } else {
   U count=0;
   asm volatile("1: ldapr %0,[%2]\n add %1,%1,#1\n cmp %0,%3\n b.ne 1b"
                :"=&r"(now),"+&r"(count):"r"(ack),"r"(seq):"memory","cc");
   first+=count==1;
  }
  if constexpr(which==0){
   checksum+=now;
   last=(variant==19?seq:now);
  }else if constexpr(which==1){
   last=now;
  }else{
   U val=R(*(variant==11?route(p.payload,now):p.payload)).load(memory_order_acquire);
   checksum+=val;
   last=now;
  }
 }
 l.ns=chrono::duration<double,nano>(Clock::now()-t).count()/n;
 l.total=first;
 if constexpr(which!=1)assert(checksum==U(steps)*(2*start+steps+1)/2);
 assert(last==start+steps);
}
template<size_t...I>constexpr auto obs(index_sequence<I...>){return array{observer<lag[I%L],I/L>...};}
template<size_t...I>constexpr auto workers(index_sequence<I...>){return array{worker<I/2,bool(I%2)>...};}
template<size_t...I>constexpr auto readers(index_sequence<I...>){return array{reader<I>...};}
int main(int argc,char **argv){
 assert(argc==3);unsigned seed=atoi(argv[1]),nt=atoi(argv[2]);
 mt19937 rng(seed);
 auto spot=[&](int k){return room[k].words+(rng()%110)*16;};
 Lines line{spot(2),spot(0),spot(3),spot(1)};
 vector<Case> jobs;
 for(unsigned t=0;t<nt;t++){
  int first=jobs.size();
  for(int r:clients)for(int w:servers)for(int p=0;p<L*O;p++)for(int off:offsets)
   jobs.push_back({int(t),p,off,w,r});
  shuffle(jobs.begin()+first,jobs.end(),rng);
 }
 vector<Log>A(jobs.size()),B(jobs.size()),C(jobs.size());
 constexpr auto watchers=obs(make_index_sequence<L*O>{});
 constexpr auto reply=workers(make_index_sequence<8>{});
 constexpr auto request=readers(make_index_sequence<20>{});
 thread b([&]{
  for(size_t j=0;j<jobs.size();j++){
   auto k=jobs[j];
   B[j].a=tag();reply[k.writer*2+(k.reader>=2)](line,j*steps);B[j].b=tag();
  }
 });
 thread c([&]{
  U v=0;
  for(size_t j=0;j<jobs.size();j++){
   auto k=jobs[j];C[j].a=tag();
   v=watchers[k.probe](line.go,line.payload+k.offset,j*steps,v,C[j]);
   C[j].b=tag();
  }
 });
 for(size_t j=0;j<jobs.size();j++){
  A[j].a=tag();request[jobs[j].reader](line,j*steps,A[j]);A[j].b=tag();
 }
 b.join();c.join();
 assert(*line.payload==jobs.size()*steps&&*line.req==*line.payload&&*line.go==*line.req);
 puts("seed,trial,op,lag,offset,writer,reader,ns,first,coverage,a0,a1,b0,b1,c0,c1");
 for(size_t j=0;j<jobs.size();j++){
  auto k=jobs[j];
  printf("%u,%d,%s,%d,%d,%d,%d,%.5f,%.5f,%.5f,%u,%u,%u,%u,%u,%u\n",seed,k.trial,ops[k.probe/L],lag[k.probe%L],k.offset*8,k.writer,k.reader,A[j].ns,double(A[j].total)/n,double(C[j].total)/n,A[j].a,A[j].b,B[j].a,B[j].b,C[j].a,C[j].b);
 }
}
