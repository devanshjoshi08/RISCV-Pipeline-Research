#include <algorithm>
#include <numeric>
#include <random>
#include <vector>
#include <array>
#include <iostream>
#include <ctime>
#include <cassert>
#include <cstdlib>
#include <cstdint>
#include <cstring>
using namespace std;
using U=uint64_t;
using Key=unsigned __int128;
static U now(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t{};if(clock_gettime(id,&t))abort();return U(t.tv_sec)*1000000000+t.tv_nsec;}
static int env(const char*k,int d){return getenv(k)?atoi(getenv(k)):d;}
static constexpr int count_per_page=169;
using I=uint32_t;
struct alignas(4096) Page{U word[512];};
static_assert(sizeof(Page)==4096);
struct Layout{
 int head,step,keyOffset,dataOffset,payloadStep,id;
 Layout(int h,int step,int data,int ps,int id):head(h),step(step),keyOffset(h),dataOffset(data),payloadStep(ps),id(id){
   assert(h>=3&&data+ps*(count_per_page-1)<512&&h+step*(count_per_page-1)+1<512);
 }
 int key(int pos)const{return keyOffset+step*pos;}
 int data(int pos)const{return dataOffset+payloadStep*pos;}
};
static Key target(I rank){
 U hi=rank/8,lo=(U(rank%8)<<60)+rank*0x1111ULL;
 return (Key(hi)<<64)+lo;
}
static void fill(Page* pages,I n,Layout l,I seed){
 mt19937_64 gen(seed);
 for(I j=0;j<n;j++){
   auto* p=pages[j].word;
   p[0]=count_per_page;p[1]=j;p[2]=j+1;
   for(I i=0;i<count_per_page;i++){
     Key key=target(i);
     p[l.key(i)]=U(key);p[l.key(i)+1]=U(key>>64);
     p[l.data(i)]=gen();
   }
 }
}
template<int mode> static inline bool lt(const U*p,Key q){
 U a,b;
 if constexpr(mode==0){
   Key x;memcpy(&x,p,16);return x<q;
 }else if constexpr(mode==1){
   asm volatile("ldp %0,%1,[%2]":"=r"(a),"=r"(b):"r"(p),"m"(*p),"m"(p[1]));
 }else if constexpr(mode==2){
   asm volatile("ldr %0,[%2]\n ldr %1,[%2,#8]":"=&r"(a),"=r"(b):"r"(p),"m"(*p),"m"(p[1]));
 }else if constexpr(mode==3){
   asm volatile("ldp %0,%1,[%2]\n prfm pldl1keep,[%2,#8]":"=&r"(a),"=&r"(b):"r"(p),"m"(*p),"m"(p[1]));
 }else if constexpr(mode==4){
   asm volatile("ldp %0,%1,[%2]\n prfm pldl1keep,[%2]":"=&r"(a),"=&r"(b):"r"(p),"m"(*p),"m"(p[1]));
 }else if constexpr(mode==5){
   b=p[1];U top=U(q>>64);
   if(b!=top)return b<top;
   asm volatile("ldr %0,[%1]":"=r"(a):"r"(p),"m"(*p));return a<U(q);
 }else if constexpr(mode==6){
   asm volatile("ldp %0,%1,[%2]":"=r"(a),"=r"(b):"r"(p),"m"(*p),"m"(p[1]));
 }
 return ((Key(b)<<64)+a)<q;
}
#ifndef MID
template<int mode> __attribute__((noinline)) static U lookup(const Page* pages,I n,Layout l,const Key*q,I count,int linked){
 U d=0;I page=0;
 for(I j=0;j<count;j++){
   const U* p=pages[page].word;
   Key key=q[j];
   int lo=0,hi=count_per_page-1;
   if constexpr(mode==6)asm volatile("prfm pldl1keep,[%0]"::"r"(p+l.key(hi/2)+1));
   while(lo<hi){
      int m=(lo+hi)/2;
      bool low=lt<mode>(p+l.key(m),key);
      hi=low?hi:m;
      lo=low?m+1:lo;
   }
   U v=p[l.data(lo)];
   d=d*193+v;
   page=(linked?I(v):I(key))&(n-1);
 }
 return d;
}
int main(int argc,char**argv){
 I seed=env("SEED",146);mt19937 gen(seed);
 auto work=array{lookup<0>,lookup<1>,lookup<2>,lookup<3>,lookup<4>,lookup<5>,lookup<6>};
 vector<int> modes{0,1,2,3,4,5,6};
 vector<Layout> layouts{{3,3,5,3,0},{4,3,6,3,1},{4,2,4+2*count_per_page,1,2}};
 cout<<"pages,layout,linked,trial,mode,lookups,cpu,wall,check\n";
 for(int i=1;i<argc;i++){
   I n=stoul(argv[i]);assert(n&&n<=8192&&(n&(n-1))==0);
   auto* pages=new Page[n];I count=env("COUNT",32768);
   vector<Key> q(count);
   for(int rep=-1;rep<env("REPEAT",7);rep++){
     for(auto& x:q)x=target(gen()%count_per_page);
     shuffle(layouts.begin(),layouts.end(),gen);
     U ref=0;
     for(auto l:layouts){
       fill(pages,n,l,seed);
       shuffle(modes.begin(),modes.end(),gen);
       for(int mode:modes){
         U t=now(CLOCK_THREAD_CPUTIME_ID),w=now();
         U val=work[mode](pages,n,l,q.data(),count,1);
         w=now()-w;t=now(CLOCK_THREAD_CPUTIME_ID)-t;
         if(!ref)ref=val;
         assert(ref==val);
         if(rep>=0)cout<<n<<","<<l.id<<",1,"<<rep<<","<<mode<<","<<count<<","<<t<<","<<w<<","<<val<<"\n";
       }
     }
   }
   delete[] pages;cout.flush();
 }
}
#endif
