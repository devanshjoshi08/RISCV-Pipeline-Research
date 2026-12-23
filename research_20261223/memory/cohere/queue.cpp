#define SWEEP
#include "layout.cpp"
struct Trial{int offset,step,capacity,reader,rep;};
struct alignas(128) Sample{U cpu,ns,value;};
struct alignas(128) Sem{atomic<U> a{0};};
template<int mode> static inline U consume(U*p){
 if constexpr(mode==0)return readitem(p,1);
 if constexpr(mode==1){
    uint64x2_t x,y,z,w;
    asm volatile("ldp %q0,%q1,[%4,#32]\n ldp %q2,%q3,[%4]\n prfum pldl1keep,[%4,#63]":"=w"(x),"=w"(y),"=w"(z),"=w"(w):"r"(p):"memory");
    return vaddvq_u64(x+y+z+w);
 }
 if constexpr(mode==2)return readitem(p,2);
 if constexpr(mode==3){
    uint64x2_t x,y,z,w;
    asm volatile("ldp %q0,%q1,[%4,#32]\n ldp %q2,%q3,[%4]\n prfum pldl1keep,[%4,#0]":"=w"(x),"=w"(y),"=w"(z),"=w"(w):"r"(p):"memory");
    return vaddvq_u64(x+y+z+w);
 }
}
int main(){
 mt19937 rng(env("SEED",231));
 U reps=env("REPEAT",9),loops=env("LOOPS",4096),warm=192,n=loops+warm;
 vector<Trial> trials;
 for(U r=0;r<reps;r++){
  auto start=trials.size();
  for(int off:{0,1,3})for(int stride:{8,16})for(int cap:{1,2,8,32})for(int mode:{0,1,2,3})trials.push_back({off,stride,cap,mode,int(r)});
  shuffle(trials.begin()+start,trials.end(),rng);
 }
 vector<Sample>wr(trials.size()),rd(trials.size());
 Sem setup,finished,head,tail;
 alignas(16384) U data[2048]{};
 auto reader=thread([&]{
   for(size_t j=0;j<trials.size();j++){
      while(setup.a.load(memory_order_acquire)!=j+1){}
      auto c=trials[j];U t=0,digest=0;
      for(U i=1;i<=n;i++){
        if(i==warm+1)t=now(CLOCK_THREAD_CPUTIME_ID);
        while(head.a.load(memory_order_acquire)<i){}
        auto p=data+c.offset+((i-1)&(c.capacity-1))*c.step;
        switch(c.reader){
         case 0:digest+=consume<0>(p);break;
         case 1:digest+=consume<1>(p);break;
         case 2:digest+=consume<2>(p);break;
         case 3:digest+=consume<3>(p);break;
        }
        tail.a.store(i,memory_order_release);
      }
      rd[j]={now(CLOCK_THREAD_CPUTIME_ID)-t,0,digest};
      finished.a.store(j+1,memory_order_release);
   }
 });
 for(size_t j=0;j<trials.size();j++){
    auto c=trials[j];U t=0,w=0;
    head.a.store(0,memory_order_relaxed);tail.a.store(0,memory_order_relaxed);
    setup.a.store(j+1,memory_order_release);
    for(U i=1;i<=n;i++){
      while(tail.a.load(memory_order_acquire)+c.capacity<i){}
      if(i==warm+1){t=now(CLOCK_THREAD_CPUTIME_ID);w=now();}
      auto p=data+c.offset+((i-1)&(c.capacity-1))*c.step;
      writeitem(p,i,1);head.a.store(i,memory_order_release);
    }
    while(tail.a.load(memory_order_acquire)<n){}
    wr[j]={now(CLOCK_THREAD_CPUTIME_ID)-t,now()-w,0};
    while(finished.a.load(memory_order_acquire)!=j+1){}
 }
 reader.join();
 cout<<"offset,stride,cap,mode,trial,items,ns,cpu1,cpu2,digest\n";
 for(size_t i=0;i<trials.size();i++){
   auto c=trials[i];auto a=wr[i],b=rd[i];
   assert(b.value==4*n*(n+1)+28*n);
   cout<<c.offset*8<<","<<c.step*8<<","<<c.capacity<<","<<c.reader<<","<<c.rep<<","<<loops<<","<<a.ns<<","<<a.cpu<<","<<b.cpu<<","<<b.value<<"\n";
 }
}
