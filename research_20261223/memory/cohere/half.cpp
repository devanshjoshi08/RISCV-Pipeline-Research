#define SWEEP
#include "layout.cpp"
struct Trial{int off,kind,read,marker,ack,rep,base;};
struct alignas(128) Writer{U wall,cpu,spins;};
struct alignas(128) Reader{U cpu,spins,digest;};
struct alignas(128) Sem{atomic<U> a{0};};
static inline void put(U* p,U i,int kind){
 if(kind&1)p[0]=i;
 if(kind&2)p[1]=i+1;
 if(kind&4)p[-1]=i+2;
 if(kind&8)p[2]=i+3;
}
static inline U get(U* p,int mode){
 auto one=[&](){uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p):"memory");return vaddvq_u64(a);};
 auto half=[&](int pos){asm volatile("ldr xzr,[%0]"::"r"(p+pos):"memory");};
 if(mode==0){
   U x,y;
   asm volatile("ldr %0,[%2]\n ldr %1,[%2,#8]":"=&r"(x),"=r"(y):"r"(p):"memory");return x+y;
 }
 if(mode==1)return one();
 if(mode==2){half(0);return one();}
 if(mode==3){half(1);return one();}
 if(mode==4){half(-1);return one();}
 if(mode==5){half(2);return one();}
 if(mode==6){auto z=one();half(0);return z;}
 if(mode==7){auto z=one();half(1);return z;}
 if(mode==8){auto z=one();half(-1);return z;}
 if(mode==9){auto z=one();half(2);return z;}
 if(mode==10){half(-1);half(2);return one();}
 if(mode==11){
    uint64x2_t a,b;
    asm volatile("ldp %q0,%q1,[%2]":"=w"(a),"=w"(b):"r"(p):"memory");
    return vaddvq_u64(a);
 }
 if(mode==12){
    uint64x2_t a,b;
    asm volatile("ldp %q0,%q1,[%2,#-16]":"=w"(a),"=w"(b):"r"(p):"memory");
    return vaddvq_u64(b);
 }
 abort();
}
int main(){
 mt19937 rand(env("SEED",191));
 const U reps=env("REPEAT",9),loops=env("LOOPS",1024),warm=96,m=loops+warm;
 int which=env("WHICH",0);
 vector<Trial> trials;
 for(U r=0;r<reps;r++){
   size_t f=trials.size();
   int base=16*(rand()%64);
   auto add=[&](int off,int kind,int read,int mark=128,int ack=384){
     assert(mark<off-2||mark>=off+4);
     assert(ack<off-2||ack>=off+4);
     assert(mark!=ack);
     trials.push_back({off,kind,read,mark,ack,int(r),base});
   };
   if(which==0){
     for(int off:{6,7,14,15})for(int k:{0,1,2,3,4,8,12})for(int ld=0;ld<=12;ld++)add(off,k,ld);
   }else if(which==1){
     for(int off:{7,15})for(int k:{1,2,3})for(int ld:{0,1,5,9})for(int x=-4;x<=4;x++)if(x<=-3||x>=4)add(off,k,ld,off+x);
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
    for(int idx=-2;idx<=3;idx++)base[c.off+idx]=0;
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
   U expected=((c.kind&1)?sum:0)+((c.kind&2)?sum+m:0);
   assert(expected==b.digest);
   cout<<c.rep<<","<<c.off*8<<","<<c.kind<<","<<c.read<<","<<c.marker*8<<","<<loops<<","<<a.wall<<","<<a.cpu<<","<<b.cpu<<","<<a.spins<<","<<b.spins<<","<<b.digest<<","<<c.ack*8<<","<<c.base*8<<"\n";
 }
}
