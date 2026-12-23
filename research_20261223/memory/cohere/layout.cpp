#include <array>
#include <atomic>
#include <algorithm>
#include <random>
#include <thread>
#include <vector>
#include <numeric>
#include <iostream>
#include <ctime>
#include <cassert>
#include <cstdlib>
#include <cstdint>
#include <arm_neon.h>
using namespace std;
using U=uint64_t;
static U now(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t{};if(clock_gettime(id,&t))abort();return U(t.tv_sec)*1000000000+t.tv_nsec;}
static int env(const char* name,int d){return getenv(name)?atoi(getenv(name)):d;}
struct Case{int off,kind,load,mark;};
static inline void writeitem(U* p,U i,int kind){
 if(kind<=1){
   if(kind==0)
     asm volatile("str %1,[%0]\n str %2,[%0,#8]\n str %3,[%0,#16]\n str %4,[%0,#24]\n str %5,[%0,#32]\n str %6,[%0,#40]\n str %7,[%0,#48]\n str %8,[%0,#56]"::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory");
   else
     asm volatile("stp %1,%2,[%0]\n stp %3,%4,[%0,#16]\n stp %5,%6,[%0,#32]\n stp %7,%8,[%0,#48]"::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory");
 }else if(kind<=3){
   uint64x2_t a={i,i+1},b={i+2,i+3},c={i+4,i+5},d={i+6,i+7};
   if(kind==2)asm volatile("str %q1,[%0]\n str %q2,[%0,#16]\n str %q3,[%0,#32]\n str %q4,[%0,#48]"::"r"(p),"w"(a),"w"(b),"w"(c),"w"(d):"memory");
   else asm volatile("stp %q1,%q2,[%0]\n stp %q3,%q4,[%0,#32]"::"r"(p),"w"(a),"w"(b),"w"(c),"w"(d):"memory");
 }else abort();
}
static U readitem(U* values,int load){
 if(!load)return 0;
 if(load==1){
   U sum=0;
   for(int k=0;k<8;k++)sum+=values[k];
   return sum;
 }
 if(load==2){
   U sum=0;
   for(int k=0;k<8;k++){sum+=values[k];asm volatile("":::"memory");}
   return sum;
 }
 return values[load==3?0:7];
}
#ifndef SWEEP
struct Stats{U wall,cpu1,cpu2,spin1,spin2,digest;};
static Stats trial(Case c,U loops,U* rows){
 atomic_ref<U> mark(rows[c.mark]),ack(rows[384]);
 mark.store(0,memory_order_relaxed);
 ack.store(0,memory_order_relaxed);
 constexpr U warm=192;
 Stats s{};
 auto payload=rows+c.off;
 U rs=0;
 auto reader=thread([&]{
   U start=0,d=0;
   for(U i=1;i<=warm+loops;i++){
     if(i==warm+1){start=now(CLOCK_THREAD_CPUTIME_ID);rs=0;}
     while(mark.load(memory_order_acquire)!=i)rs++;
     d+=readitem(payload,c.load);
     ack.store(i,memory_order_release);
   }
   s.cpu2=now(CLOCK_THREAD_CPUTIME_ID)-start;
   s.digest=d;
 });
 U ws=0,start=0,wt=0;
 for(U i=1;i<=warm+loops;i++){
   while(ack.load(memory_order_acquire)!=i-1)ws++;
   if(i==warm+1){start=now(CLOCK_THREAD_CPUTIME_ID);wt=now();ws=0;}
   writeitem(payload,i,c.kind);
   mark.store(i,memory_order_release);
 }
 while(ack.load(memory_order_acquire)!=warm+loops)ws++;
 s.wall=now()-wt;s.cpu1=now(CLOCK_THREAD_CPUTIME_ID)-start;
 reader.join();
 s.spin1=ws;s.spin2=rs;
 U n=loops+warm,sum=n*(n+1)/2;
 assert(s.digest==(c.load==0?0:c.load<=2?8*sum+28*n:c.load==3?sum:sum+7*n));
 return s;
}
int main(){
 int times=env("REPEAT",7),n=env("LOOPS",2048);
 mt19937 r(env("SEED",432));
 cout<<"trial,off,kind,read,marker,items,ns,cpu1,cpu2,spin1,spin2,digest\n";
 alignas(16384) U arena[2048]{};
 vector<Case> todo;
 vector<int> marks{128};
 if(env("NEAR",0))marks={0,7,8,15};
 for(int off=0;off<16;off++)for(int kind:{0,1,2,3})for(int load=0;load<=env("MAXLOAD",1);load++)for(int mark:marks){
   if(mark>=off&&mark<off+8)continue;
   if(env("SUB",0)&&off!=0&&off!=1&&off!=4&&off!=8&&off!=9)continue;
   todo.push_back({off,kind,load,mark});
 }
 for(int t=0;t<times;t++){
   shuffle(todo.begin(),todo.end(),r);
   U* rows=arena+16*(r()%64);
   for(auto c:todo){
      auto s=trial(c,n,rows);
      cout<<t<<","<<c.off*8<<","<<c.kind<<","<<c.load<<","<<c.mark*8<<","<<n<<","<<s.wall<<","<<s.cpu1<<","<<s.cpu2<<","<<s.spin1<<","<<s.spin2<<","<<s.digest<<"\n";
   }
   cout.flush();
 }
}
#endif
