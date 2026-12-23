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
using namespace std;
using U=uint64_t;
static U now(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t{};if(clock_gettime(id,&t))abort();return U(t.tv_sec)*1000000000+t.tv_nsec;}
static int env(const char* name,int d){return getenv(name)?atoi(getenv(name)):d;}
struct alignas(128) Line{
#ifdef HEAD
 atomic<U> mark{0};
 U payload[8]{};
#else
 U payload[8]{};
 atomic<U> mark{0};
#endif
};
static_assert(sizeof(Line)==128 && atomic<U>::is_always_lock_free);
struct Case{int gap,early,marker,back;};
__attribute__((always_inline)) static inline U work(U x,U i,int n){
 x+=i+1;
 for(int k=0;k<n;k++){
   x=x*0x5851f42d4c957f2dULL+1;
   asm volatile("":"+r"(x));
 }
 return x;
}
static inline void writeitem(U* values,U i,int gap,int early){
 U x=0xabcde + i;
 if(early==0){
   for(int k=0;k<8;k++){
     x=work(x,k,gap);
     values[k]=x;
#ifdef SYNC
     asm volatile("dsb ishst" ::: "memory");
#endif
     asm volatile("" ::: "memory");
   }
 }else{
   U local[8];
   for(int k=0;k<8;k++)local[k]=x=work(x,k,gap);
   asm volatile(""::"r"(x):"memory");
   for(int k=0;k<8;k++)values[k]=local[k];
 }
}
static U readitem(U* values){
 U sum=0;for(int k=0;k<8;k++)sum+=values[k];return sum;
}
struct Stats{U wall,cpu1,cpu2,spin1,spin2,digest;};
static Stats trial(Case c,U loops,Line* rows){
 auto& mark=rows[c.marker].mark;
 auto& ack=rows[16].mark;
 mark.store(0,memory_order_relaxed);
 ack.store(0,memory_order_relaxed);
 constexpr U warm=256;
 Stats s{};
 auto payload=rows[0].payload;
 U rs=0;
 auto reader=thread([&]{
   U start=0,d=0;
   for(U i=1;i<=warm+loops;i++){
     if(i==warm+1){start=now(CLOCK_THREAD_CPUTIME_ID);rs=0;}
     U v;
     while((v=mark.load(memory_order_acquire))!=i){
       rs++;
       for(int k=0;k<c.back;k++)asm volatile("nop");
     }
#ifdef DEP
     U z;
     asm volatile("eor %0, %1, %1":"=r"(z):"r"(v));
     d+=readitem(payload+z);
#else
     d+=readitem(payload);
#endif
     ack.store(i,memory_order_release);
   }
   s.cpu2=now(CLOCK_THREAD_CPUTIME_ID)-start;
   s.digest=d;
 });
 U ws=0,start=0,wt=0;
 for(U i=1;i<=warm+loops;i++){
   while(ack.load(memory_order_acquire)!=i-1)ws++;
   if(i==warm+1){start=now(CLOCK_THREAD_CPUTIME_ID);wt=now();ws=0;}
   writeitem(payload,i,c.gap,c.early);
   mark.store(i,memory_order_release);
 }
 while(ack.load(memory_order_acquire)!=warm+loops)ws++;
 s.wall=now()-wt;s.cpu1=now(CLOCK_THREAD_CPUTIME_ID)-start;
 reader.join();
 s.spin1=ws;s.spin2=rs;
 return s;
}
int main(){
 int times=env("REPEAT",9),n=env("LOOPS",4096);
 mt19937 r(env("SEED",132));
 cout<<"trial,gap,defer,marker,back,items,ns,cpu1,cpu2,spin1,spin2,digest\n";
 alignas(16384) Line arena[128];
 vector<Case> todo;
 vector<int> gaps{0,4,16,64};
 if(env("BACK",0))gaps={0,16,64};
 for(int gap:gaps)for(int early:{0,1})for(int marker:{0,1,8}){
    if(env("BACK",0)){for(int back:{0,16,64,256})todo.push_back({gap,early,marker,back});}
    else todo.push_back({gap,early,marker,0});
 }
 for(int t=0;t<times;t++){
   shuffle(todo.begin(),todo.end(),r);
   Line* rows=arena+r()%64;
   for(auto c:todo){
      auto s=trial(c,n,rows);
      cout<<t<<","<<c.gap<<","<<c.early<<","<<c.marker<<","<<c.back<<","<<n<<","<<s.wall<<","<<s.cpu1<<","<<s.cpu2<<","<<s.spin1<<","<<s.spin2<<","<<s.digest<<"\n";
   }
   cout.flush();
 }
}
