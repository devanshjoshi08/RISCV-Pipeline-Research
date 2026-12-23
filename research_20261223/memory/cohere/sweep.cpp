#define SWEEP
#include "layout.cpp"
struct Trial{int off,kind,read,marker,ack,rep,base;};
struct alignas(128) Writer{U wall,cpu,spins;};
struct alignas(128) Reader{U cpu,spins,digest;};
struct alignas(128) Sem{atomic<U> a{0};};
static inline void put(U* p,U i,int k){
 if(k<4){writeitem(p,i,k);return;}
 #define INPUTS ::"r"(p),"r"(i),"r"(i+1),"r"(i+2),"r"(i+3),"r"(i+4),"r"(i+5),"r"(i+6),"r"(i+7):"memory"
 if(k==4){
   asm volatile("stp %7,%8,[%0,#48]\n stp %5,%6,[%0,#32]\n stp %3,%4,[%0,#16]\n stp %1,%2,[%0]" INPUTS);
 }else if(k==5){
   asm volatile("stp %1,%2,[%0]\n stp %3,%4,[%0,#16]\n stp %5,%6,[%0,#32]\n str %7,[%0,#48]\n str %8,[%0,#56]" INPUTS);
 }else if(k==6){
   asm volatile("str %1,[%0]\n str %2,[%0,#8]\n str %3,[%0,#16]\n str %4,[%0,#24]\n str %5,[%0,#32]\n str %6,[%0,#40]\n stp %7,%8,[%0,#48]" INPUTS);
 }else abort();
 #undef INPUTS
}
static inline U get(U* p,int load){
 if(load<5)return readitem(p,load);
 if(load==5||load==6){
    uint64x2_t a,b,c,d;
    if(load==5)asm volatile("ldp %q0,%q1,[%4]\n ldp %q2,%q3,[%4,#32]":"=w"(a),"=w"(b),"=w"(c),"=w"(d):"r"(p):"memory");
    else asm volatile("ldp %q2,%q3,[%4,#32]\n ldp %q0,%q1,[%4]":"=w"(a),"=w"(b),"=w"(c),"=w"(d):"r"(p):"memory");
    return vaddvq_u64(a+b+c+d);
 }
 if(load==7){
    uint64x2_t a;
    asm volatile("ldr %q0,[%1,#48]":"=w"(a):"r"(p):"memory");
    return vaddvq_u64(a);
 }
 if(load==8){
    U a,b;
    asm volatile("ldr %0,[%2,#48]\n ldr %1,[%2,#56]":"=&r"(a),"=r"(b):"r"(p):"memory");
    return a+b;
 }
 if(load==9)return p[0]+p[7];
 abort();
}
int main(){
 mt19937 rand(env("SEED",1581));
 const U reps=env("REPEAT",9),loops=env("LOOPS",1024),warm=96,m=loops+warm;
 int which=env("WHICH",0);
 vector<Trial> trials;
 for(U r=0;r<reps;r++){
   size_t f=trials.size();
   int base=16*(rand()%64);
   auto add=[&](int off,int kind,int read,int mark=128,int ack=384){
     assert(mark<off||mark>=off+8);
     assert(ack<off||ack>=off+8);
     assert(mark!=ack);
     trials.push_back({off,kind,read,mark,ack,int(r),base});
   };
   if(which==0){
     for(int off:{0,1,9})for(int k:{0,1})for(int x=0;x<16;x++)for(int ack:{384,392})add(off,k,1,128+x,ack);
   }else if(which==1){
     for(int off:{0,1,3,5,7,9})for(int k:{0,1,2,3,4,5,6})for(int ld:{0,1,2,5,6,7,8,9})add(off,k,ld);
   }else if(which==2){
     for(int off:{0,1,3,5,7,9})for(int k:{0,1})for(int ld:{1,5,7})for(int mark=32;mark<=256;mark+=16)add(off,k,ld,mark);
   }else abort();
   shuffle(trials.begin()+f,trials.end(),rand);
 }
 vector<Writer>w(trials.size());
 vector<Reader>r(trials.size());
 Sem setup,finished;
 alignas(16384) U arena[2048]{};
 auto reader=thread([&]{
  for(size_t j=0;j<trials.size();j++){
    while(setup.a.load(memory_order_acquire)!=j+1){}
    {auto c=trials[j];auto base=arena+c.base;
    atomic_ref<U> ready(base[c.marker]),ack(base[c.ack]);
    U t=0,spins=0,digest=0;
    for(U i=1;i<=m;i++){
       if(i==warm+1){t=now(CLOCK_THREAD_CPUTIME_ID);spins=0;}
       while(ready.load(memory_order_acquire)!=i)spins++;
       digest+=get(base+c.off,c.read);
       ack.store(i,memory_order_release);
    }
    r[j]={now(CLOCK_THREAD_CPUTIME_ID)-t,spins,digest};
    }
    finished.a.store(j+1,memory_order_release);
  }
 });
 for(size_t j=0;j<trials.size();j++){
    auto c=trials[j];auto base=arena+c.base;
    atomic_ref<U> ready(base[c.marker]),ack(base[c.ack]);
    ready.store(0,memory_order_relaxed);ack.store(0,memory_order_relaxed);
    setup.a.store(j+1,memory_order_release);
    U t=0,wall=0,spins=0;
    for(U i=1;i<=m;i++){
       while(ack.load(memory_order_acquire)!=i-1)spins++;
       if(i==warm+1){t=now(CLOCK_THREAD_CPUTIME_ID);wall=now();spins=0;}
       put(base+c.off,i,c.kind);
       ready.store(i,memory_order_release);
    }
    while(ack.load(memory_order_acquire)!=m)spins++;
    w[j]={now()-wall,now(CLOCK_THREAD_CPUTIME_ID)-t,spins};
    while(finished.a.load(memory_order_acquire)!=j+1){}
 }
 reader.join();
 cout<<"trial,off,kind,read,marker,items,ns,cpu1,cpu2,spin1,spin2,digest,ack,base\n";
 for(size_t j=0;j<trials.size();j++){
   auto c=trials[j];auto a=w[j];auto b=r[j];
   U sum=m*(m+1)/2;
   U expected=(c.read==0?0:c.read==3?sum:c.read==4?sum+7*m:c.read>=7?2*sum+(c.read==9?7:13)*m:8*sum+28*m);
   assert(expected==b.digest);
   cout<<c.rep<<","<<c.off*8<<","<<c.kind<<","<<c.read<<","<<c.marker*8<<","<<loops<<","<<a.wall<<","<<a.cpu<<","<<b.cpu<<","<<a.spins<<","<<b.spins<<","<<b.digest<<","<<c.ack*8<<","<<c.base*8<<"\n";
 }
}
