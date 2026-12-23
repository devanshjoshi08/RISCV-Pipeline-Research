#define main hidden_test
#include "m5align.cc"
#undef main
template<int kind,int mode=0> void run(int t,int base,mt19937&g){
 atomic_ref<U> ready(rows[base+128]),done(rows[base+384]);ready.store(0);done.store(0);
 U sum=0;
 vector<int> offsets;
 for(int j=0;j<16;j++)offsets.push_back(j);shuffle(offsets.begin(),offsets.end(),g);
 double times[16]{};
 thread peer([&]{
   U s=0,b=0;
   for(int off:offsets){
    U*p=rows+base+off;
    for(U i=1;i<=warm+N;i++){
      while(ready.load(memory_order_acquire)!=i+b){}
      if constexpr(mode==0)for(int j=0;j<8;j++)s+=p[j];
      if constexpr(mode==1)s+=p[0];
      if constexpr(mode==3)for(int j=0;j<8;j++)s+=((volatile U*)p)[j];
      if constexpr(mode==4)s+=p[0]+p[7];
      done.store(i+b,memory_order_release);
    }
    b+=warm+N;
   }
   sum=s;
 });
 Clock::time_point time;U b=0;
 for(int off:offsets){
  U*p=rows+base+off;
  for(U i=1;i<=warm+N;i++){
   while(done.load(memory_order_acquire)!=b+i-1){}
   if(i==warm+1)time=Clock::now();
   produce<kind>(p,i);ready.store(i+b,memory_order_release);
  }
  b+=warm+N;
  while(done.load(memory_order_acquire)!=b){}
  times[off]=chrono::duration<double,nano>(Clock::now()-time).count()/N;
 }
 peer.join();
 U v=U(warm+N)*(warm+N+1)/2;
 assert(sum==16*(mode==1?v:mode==2?0:mode==4?2*v+7*(warm+N):8*v+28*(warm+N)));
 for(int off:offsets)printf("%d,%d,%d,%d,%.6f\n",t,base*8,mode?mode+3:kind,off*8,times[off]);
}
int main(){
 mt19937 g(1383);
 vector<int> cases;
 for(int j=0;j<8;j++)cases.push_back(j);
 puts("trial,base,kind,offset,ns");
 for(int t=0;t<12;t++){
   int base=16*(g()%64);shuffle(cases.begin(),cases.end(),g);
   for(int k:cases){
      void(*fn[])(int,int,mt19937&)={run<0>,run<1>,run<2>,run<3>,run<1,1>,run<1,2>,run<1,3>,run<1,4>};
      fn[k](t,base,g);
   }
   fflush(stdout);
 }
}
