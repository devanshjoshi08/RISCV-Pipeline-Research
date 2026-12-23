// Unprivileged dependent-link benchmark. Every speculative target here is a valid array location.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
using I=uint32_t;using W=uint64_t;
static inline void check(bool b){if(!b)throw runtime_error("check");}
template<int probe>static inline void ask(const W*p,W id){
 #define HINT(s) asm volatile(s : : "r"(p),"r"(id) : "memory","x14")
 if constexpr(probe==0){HINT("nop");}
 else if constexpr(probe==1){HINT("prfm pldl1keep,[%x0,%x1,lsl #3]");}
 else if constexpr(probe==2){HINT("ldr xzr,[%x0,%x1,lsl #3]");}
 else if constexpr(probe==3){HINT("ldr x14,[%x0,%x1,lsl #3]");}
 else if constexpr(probe==4){HINT("prfm pldl2keep,[%x0,%x1,lsl #3]");}
 else if constexpr(probe==5){HINT("prfm pldl1strm,[%x0,%x1,lsl #3]");}
 #undef HINT
}
template<int chains,int probe>
__attribute__((noinline)) W follow(const W*d,const W*h,const I*starts,I n){
 I at[chains];
 #pragma clang loop unroll(full)
 for(int k=0;k<chains;k++)at[k]=starts[k];
 #pragma clang loop unroll(disable)
 for(I i=0;i<n;i++){
   #pragma clang loop unroll(full)
   for(int k=0;k<chains;k++){
      W pair;
      asm volatile("ldr %x0,[%x1,%w2,uxtw #3]":"=r"(pair):"r"(d),"r"(at[k]):"memory");
      ask<probe>(h,pair>>32);at[k]=I(pair);
   }
 }
 W sum=0;
 for(int k=0;k<chains;k++)sum=sum*100019+at[k];
 return sum;
}
using Fn=W(*)(const W*,const W*,const I*,I);
template<int chains>auto table(){
 return array<Fn,6>{follow<chains,0>,follow<chains,1>,follow<chains,2>,follow<chains,3>,follow<chains,4>,follow<chains,5>};
}
template<int chains>void run(const W*data,const vector<I>&path,I steps,I lead,I rep,mt19937&gen){
 using clock=chrono::steady_clock;
 I n=path.size();const auto f=table<chains>();
 struct Arm{I d,h,method;};
 vector<Arm>arms;
 for(I d:{0,8})for(I h:{0,8})for(I meth=0;meth<6;meth++){
    if((!meth&&h)||(meth>=4&&h!=d))continue;
    arms.push_back({d,h,meth});
 }
 shuffle(arms.begin(),arms.end(),gen);
 // Nonoverlapping traversals across timed variants when the working set permits.
 int count=0;I phase=gen()%n;
 for(auto [d,h,method]:arms){
    I r=steps/chains,start=(phase+count*r)%n;
    I at[chains];W reference=0;
    for(I k=0;k<chains;k++){
       I v=start+k*(n/chains);
       at[k]=path[v%n]*16;
       reference=reference*100019+path[(v+r)%n]*16;
    }
    auto t0=clock::now();W z=f[method](data+d,data+h,at,r);auto t1=clock::now();
    check(z==reference);
    auto ns=chrono::duration_cast<chrono::nanoseconds>(t1-t0).count();
    printf("%u,%u,%u,%d,%d,%u,%u,%u,%u,%lld,%llu\n",n,rep,lead,chains,count++,d*8,h*8,method,r*chains,(long long)ns,(unsigned long long)z);
 }
 fflush(stdout);
}
int main(int argc,char**argv){
 check(argc==5);
 I n=I(atoi(argv[1]))*8192,steps=atoi(argv[2]),reps=atoi(argv[3]),seed=atoi(argv[4]);
 check(n>128&&n<(1u<<26)&&steps>=8&&steps<n&&reps>0);
 mt19937 gen(seed);
 W*data=nullptr;check(!posix_memalign((void**)&data,16384,size_t(n)*128));
 vector<I>path(n);iota(path.begin(),path.end(),0);shuffle(path.begin(),path.end(),gen);
 printf("rows,rep,lead,chains,order,demand,hint,method,steps,ns,digest\n");
 array<I,3>lead={2,6,16};
 for(I rep=0;rep<reps;rep++){
   shuffle(lead.begin(),lead.end(),gen);
   for(I d:lead){
     for(I j=0;j<n;j++){
       W a=path[(j+1)%n]*16,b=path[(j+d)%n]*16;
       data[path[j]*16]=data[path[j]*16+8]=a+(b<<32);
     }
     if(rep&1)run<4>(data,path,steps,d,rep,gen);
     run<1>(data,path,steps,d,rep,gen);
     if(!(rep&1))run<4>(data,path,steps,d,rep,gen);
   }
 }
 free(data);
}
