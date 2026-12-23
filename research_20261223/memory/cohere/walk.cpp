#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using U=uint64_t;
using I=uint32_t;
static U now(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t{};if(clock_gettime(id,&t))abort();return U(t.tv_sec)*1000000000+t.tv_nsec;}
static int env(const char*k,int d){return getenv(k)?atoi(getenv(k)):d;}
template<class T,int k> inline void bounds(const T* p,U &start,U &end){
 T x,y;
 if constexpr(k==0){x=*p;y=p[1];}
 else if constexpr(sizeof(T)==8){
   if constexpr(k==2)asm volatile("ldr %0,[%2]\n ldr %1,[%2,#8]":"=&r"(x),"=r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==1)asm volatile("ldp %0,%1,[%2]":"=r"(x),"=r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==3)asm volatile("ldp %0,%1,[%2]\n prfm pldl1keep,[%2,#8]":"=&r"(x),"=&r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==4)asm volatile("ldp %0,%1,[%2]\n prfm pldl1keep,[%2]":"=&r"(x),"=&r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==5)asm volatile("ldp %0,%1,[%2]\n nop":"=&r"(x),"=&r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
 }else{
   if constexpr(k==2)asm volatile("ldr %w0,[%2]\n ldr %w1,[%2,#4]":"=&r"(x),"=r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==1)asm volatile("ldp %w0,%w1,[%2]":"=r"(x),"=r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==3)asm volatile("ldp %w0,%w1,[%2]\n prfum pldl1keep,[%2,#4]":"=&r"(x),"=&r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==4)asm volatile("ldp %w0,%w1,[%2]\n prfum pldl1keep,[%2,#0]":"=&r"(x),"=&r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
   if constexpr(k==5)asm volatile("ldp %w0,%w1,[%2]\n nop":"=&r"(x),"=&r"(y):"r"(p),"m"(p[0]),"m"(p[1]));
 }
 start=x;end=y;
}
template<class T,int k,int w>
__attribute__((noinline)) static U walk(const T* offsets,const I* adj,I steps,I first,I rng){
 array<I,w> id{};
 for(int i=0;i<w;i++)id[i]=first+i;
 U sum=0;
 for(I j=0;j<steps;j++){
   for(I i=0;i<w;i++){
     U start,end;
     bounds<T,k>(offsets+id[i],start,end);
     rng=rng*1664525U+1013904223U;
     I rank=U(I(end-start))*rng>>32;
     id[i]=adj[start+rank];
     sum+=id[i];
   }
 }
 return sum;
}
template<class T,int w> static void run(const T* offsets,const I* adj,I n,mt19937 &gen){
 auto fn=array{walk<T,0,w>,walk<T,1,w>,walk<T,2,w>,walk<T,3,w>,walk<T,4,w>,walk<T,5,w>};
 vector<int> modes{0,1,2,3,4,5};
 I steps=env("COUNT",131072)/w;
 for(int r=-1;r<env("REPEAT",9);r++){
   shuffle(modes.begin(),modes.end(),gen);
   I seed=gen(),first=gen()%(n-w);
   U ref=0;
   for(int k:modes){
      U t=now(CLOCK_THREAD_CPUTIME_ID),wall=now();
      U value=fn[k](offsets,adj,steps,first,seed);
      wall=now()-wall;t=now(CLOCK_THREAD_CPUTIME_ID)-t;
      if(!ref)ref=value;
      assert(value==ref);
      if(r>=0)cout<<n<<","<<sizeof(T)<<","<<w<<","<<r<<","<<k<<","<<steps*w<<","<<t<<","<<wall<<","<<value<<"\n";
   }
 }
 cout.flush();
}
int main(int argc,char**argv){
 mt19937 gen(env("SEED",901));
 cout<<"n,size,w,trial,mode,steps,cpu,wall,check\n";
 for(int i=1;i<argc;i++){
   I n=stoul(argv[i]);assert(n>=256&&n<=1048576);
   mt19937 graph(env("GRAPH",2071));
   U* x=nullptr;I* y=nullptr;
   if(posix_memalign((void**)&x,16384,(n+1)*sizeof(U))||posix_memalign((void**)&y,16384,(n+1)*sizeof(I)))abort();
   x[0]=y[0]=0;
   for(I j=0;j<n;j++)x[j+1]=y[j+1]=y[j]+1+graph()%7;
   vector<I> edges(y[n]);
   for(auto&v:edges)v=graph()%n;
   run<U,1>(x,edges.data(),n,gen);run<I,1>(y,edges.data(),n,gen);
   run<U,8>(x,edges.data(),n,gen);run<I,8>(y,edges.data(),n,gen);
   free(x);free(y);
 }
}
