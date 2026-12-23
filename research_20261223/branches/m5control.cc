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
      U seen;
      do{seen=ready.load(mode==1?memory_order_seq_cst:mode==2?memory_order_relaxed:memory_order_acquire);}while(seen!=i+b);
      if constexpr(mode==2)atomic_thread_fence(memory_order_acquire);
      if constexpr(mode==3)atomic_thread_fence(memory_order_seq_cst);
      if constexpr(mode==4)asm volatile("isb":::"memory");
      if constexpr(mode==5)asm volatile(".rept 32\nnop\n.endr":::"memory");
      U*r=p;
      if constexpr(mode==6){
         U sel;asm volatile("lsr %x0,%x1,#31":"=r"(sel):"r"(seen));r+=sel;
      }
      if constexpr(mode<=6)for(int j=0;j<8;j++)s+=r[j];
      if constexpr(mode==7||mode==9||mode==10){
         for(int j=0;j<8;j+=2){
            U a,c;
            if constexpr(mode==7)asm volatile("ldp %x0,%x1,[%2]":"=r"(a),"=r"(c):"r"(p+j):"memory");
            if constexpr(mode==9)asm volatile("ldp %d0,%d1,[%2]":"=w"(a),"=w"(c):"r"(p+j):"memory");
            if constexpr(mode==10)asm volatile("ldr %x0,[%2]\nldr %x1,[%2,#8]":"=&r"(a),"=r"(c):"r"(p+j):"memory");
            s+=a+c;
         }
      }
      if constexpr(mode==8||mode==11){
         for(int j=0;j<8;j+=2){
           uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p+(mode==8?j:(j+4)%8)):"memory");
           s+=a[0]+a[1];
         }
      }
      if constexpr(mode>=12){
         int k=(mode-12)*2;
         for(int j=0;j<8;j+=2){
            if(j==k){
               uint64x2_t a;asm volatile("ldr %q0,[%1]":"=w"(a):"r"(p+j):"memory");
               s+=a[0]+a[1];
            }else{
               U a,c;
               asm volatile("ldr %x0,[%2]\nldr %x1,[%2,#8]":"=&r"(a),"=r"(c):"r"(p+j):"memory");
               s+=a+c;
            }
         }
      }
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
 assert(sum==16*(8*v+28*(warm+N)));
 for(int off:offsets)printf("%d,%d,%d,%d,%.6f\n",t,base*8,mode,off*8,times[off]);
}
int main(){
 mt19937 g(1383);
 vector<int> cases;
 for(int j=0;j<16;j++)cases.push_back(j);
 puts("trial,base,kind,offset,ns");
 for(int t=0;t<10;t++){
   int base=16*(g()%64);shuffle(cases.begin(),cases.end(),g);
   for(int k:cases){
      void(*fn[])(int,int,mt19937&)={run<1,0>,run<1,1>,run<1,2>,run<1,3>,run<1,4>,run<1,5>,run<1,6>,run<1,7>,run<1,8>,run<1,9>,run<1,10>,run<1,11>,run<1,12>,run<1,13>,run<1,14>,run<1,15>};
      fn[k](t,base,g);
   }
   fflush(stdout);
 }
}
