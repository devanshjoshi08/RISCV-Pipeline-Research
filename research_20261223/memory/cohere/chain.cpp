#include <array>
#include <random>
#include <vector>
#include <numeric>
#include <algorithm>
#include <ctime>
#include <cassert>
#include <iostream>
#include <cstdlib>
#include <arm_neon.h>
using namespace std;
using U=uint64_t;
static U now(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t{};if(clock_gettime(id,&t))abort();return U(t.tv_sec)*1000000000+t.tv_nsec;}
static int env(const char*k,int d){return getenv(k)?atoi(getenv(k)):d;}
template<int k> __attribute__((noinline)) static U* walk(U* p,U n){
 for(U i=0;i<n;i++){
   U next;
   if constexpr(k==0){
      U a,b;
      asm volatile("ldr %0,[%2]\n ldr %1,[%2,#8]":"=&r"(a),"=r"(b):"r"(p):"memory");
      next=a+b;
   }else if constexpr(k==1){
      U a,b;
      asm volatile("ldp %0,%1,[%2]":"=&r"(a),"=r"(b):"r"(p):"memory");
      next=a+b;
   }else{
      uint64x2_t x;
      if constexpr(k==3)asm volatile("ldr xzr,[%0,#8]"::"r"(p):"memory");
      if constexpr(k==4)asm volatile("ldr xzr,[%0]"::"r"(p):"memory");
      asm volatile("ldr %q0,[%1]":"=w"(x):"r"(p):"memory");
      if constexpr(k==5)asm volatile("ldr xzr,[%0,#8]"::"r"(p):"memory");
      if constexpr(k==6)asm volatile("prfm pldl1keep,[%0,#8]"::"r"(p):"memory");
      if constexpr(k==7)asm volatile("prfm pldl1strm,[%0,#8]"::"r"(p):"memory");
      next=vaddvq_u64(x);
   }
   p=(U*)next;
 }
 return p;
}
int main(int argc,char**argv){
 mt19937 gen(env("SEED",378));mt19937_64 hash(1258);
 vector<int> modes{0,1,2,3,4,5,6,7};
 auto fun=array{walk<0>,walk<1>,walk<2>,walk<3>,walk<4>,walk<5>,walk<6>,walk<7>};
 cout<<"kib,offset,trial,mode,count,cpu,wall\n";
 for(int i=1;i<argc;i++){
   size_t kib=stoul(argv[i]),n=kib*1024/256;
   assert(n>=64&&kib<=65536);
   size_t count=n*max(size_t(1),size_t(env("MIN",32768))/n);
   U* base=nullptr;
   if(posix_memalign((void**)&base,16384,n*256))abort();
   vector<size_t> order(n);iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),gen);
   vector<int> positions{6,7,14,15};shuffle(positions.begin(),positions.end(),gen);
   for(int off:positions){
     auto addr=[&](size_t j){return base+order[j%n]*32+off;};
     for(size_t j=0;j<n;j++){auto p=addr(j);p[0]=hash();p[1]=(U)addr(j+1)-p[0];}
     for(int r=-1;r<env("REPEAT",7);r++){
       shuffle(modes.begin(),modes.end(),gen);
       for(int m:modes){
         auto p=addr(0);U c=now(CLOCK_THREAD_CPUTIME_ID),t=now();
         auto end=fun[m](p,count);t=now()-t;c=now(CLOCK_THREAD_CPUTIME_ID)-c;
         assert(end==p);
         if(r>=0)cout<<kib<<","<<off*8<<","<<r<<","<<m<<","<<count<<","<<c<<","<<t<<"\n";
       }
     }
   }
   free(base);cout.flush();
 }
}
