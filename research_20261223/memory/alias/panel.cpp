#include <sys/mman.h>
#include <sys/resource.h>
#include <fcntl.h>
#include <unistd.h>
#include <ctime>
#include <random>
#include <array>
#include <algorithm>
#include <vector>
#include <string>
#include <cstdint>
#include <iostream>
#include <cstring>
#include <cassert>
using namespace std;
using U=uint64_t;
static int page;
static U stamp(clockid_t id=CLOCK_MONOTONIC_RAW){timespec t{};if(clock_gettime(id,&t))abort();return t.tv_sec*1000000000ULL+t.tv_nsec;}
static int env(const char*k,int d){return getenv(k)?atoi(getenv(k)):d;}
static void need(bool ok,const char*m){if(!ok){perror(m);exit(1);}}
static U scramble(U x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Row{const U* x;const U* y;};
struct Map{
 int n,p,q,pad,fd;
 size_t bytes,span;
 U *master,*views;
 vector<Row> alias,common;
 vector<const U*> pages,flat;
 U fill=0,reserved=0,mapped=0,first=0,canon=0;
 Map(int batch,int prefix,int tail,int gap):n(batch),p(prefix),q(tail),pad(gap){
    assert(n>0&&p>0&&q>0&&pad>=0&&page%16==0);
    bytes=size_t(p+n*q)*page;span=size_t(n)*(p+q+pad)*page;
    assert(bytes<=64*1024*1024&&span<=size_t(2)*1024*1024*1024);
    char key[32];snprintf(key,sizeof(key),"/mseq-%d-%u",int(getpid()),arc4random());
    fd=shm_open(key,O_RDWR|O_CREAT|O_EXCL,0600);need(fd>=0,"shm_open");need(shm_unlink(key)==0,"unlink");
    need(ftruncate(fd,bytes)==0,"truncate");
    U t=stamp();
    master=(U*)mmap(nullptr,bytes,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    need(master!=MAP_FAILED,"canonical");
#ifdef ATTENTION
    // Independent finite positive and negative half values in approximately [1/16,1/8].
    for(size_t k=0;k<bytes/8;k++){
      const U bits=(scramble(k+31)&0x83ff83ff83ff83ffULL)|0x2c002c002c002c00ULL;
      master[k]=bits;
    }
#else
    for(size_t k=0;k<bytes/8;k++)master[k]=scramble(k+31);
#endif
    fill=stamp()-t;
    if(env("READONLY",0))need(mprotect(master,bytes,PROT_READ)==0,"readonly");
    int w=page/8;t=stamp();
    views=(U*)mmap(nullptr,span,PROT_NONE,MAP_PRIVATE|MAP_ANON,-1,0);
    need(views!=MAP_FAILED,"reserve");reserved=stamp()-t;
    alias.reserve(n);common.reserve(n);pages.reserve(n*(p+q));flat.reserve(n*(p+q));
    // Fixed mappings only replace addresses in this process's own newly reserved interval.
    for(int i=0;i<n;i++){
       U* b=views+size_t(i)*(p+q+pad)*w;
       U* tail=b+size_t(p)*w;
       off_t off=off_t(p+i*q)*page;
       t=stamp();
       need(mmap(b,size_t(p)*page,PROT_READ,MAP_SHARED|MAP_FIXED,fd,0)==b,"prefix");
       need(mmap(tail,size_t(q)*page,PROT_READ,MAP_SHARED|MAP_FIXED,fd,off)==tail,"tail");
       mapped+=stamp()-t;
       alias.push_back({b,tail});common.push_back({master,master+off/8});
       for(int k=0;k<p+q;k++){
          pages.push_back(k<p?master+size_t(k)*w:master+off/8+size_t(k-p)*w);
          flat.push_back(b+size_t(k)*w);
       }
    }
    U z=0;t=stamp();
    for(auto ptr:flat)z+=*ptr;
    first=stamp()-t;t=stamp();
    for(auto ptr:pages)z-=*ptr;
    canon=stamp()-t;assert(!z);
 }
 ~Map(){
    need(munmap(views,span)==0,"unmap alias");need(munmap(master,bytes)==0,"unmap master");close(fd);
 }
};
#ifndef ATTENTION
template<int K> static inline U consume(const U* p,U sum,unsigned off,int words){
   if constexpr(K==0) return sum+p[((sum&127)*16)&(words-1)];
   if constexpr(K==1)return sum+p[off&(words-1)];
   else if constexpr(K>1){
      auto x=p+(off&(words-K));U t=0;
      for(int j=0;j<K;j++)t+=x[j];
      return sum+t;
   }
}
template<int K,int kind> __attribute__((noinline))
U walk(const Row* a,const U*const* ptr,int n,int p,int q,int w,int reps){
   U sum=0;
   for(int it=0;it<reps;it++){
      asm volatile("":::"memory");
      for(int i=0;i<n;i++){
        if constexpr(kind==0){ // one contiguous view
          auto b=a[i].x;
          for(int j=0;j<p+q;j++)sum=consume<K>(b+size_t(j)*w,sum,unsigned(j*368),w);
        }else if constexpr(kind==1){ // two contiguous segments per row
          for(int j=0;j<p;j++)sum=consume<K>(a[i].x+size_t(j)*w,sum,unsigned(j*368),w);
          for(int j=0;j<q;j++)sum=consume<K>(a[i].y+size_t(j)*w,sum,unsigned((p+j)*368),w);
        }else{
          for(int j=0;j<p+q;j++)sum=consume<K>(ptr[i*(p+q)+j],sum,unsigned(j*368),w);
        }
      }
      asm volatile("" : "+r"(sum) :: "memory");
   }
   return sum;
}
template<int K> static U bench(Map&m,int mode,int it){
  auto a=m.alias.data(),b=m.common.data();int n=m.n,p=m.p,q=m.q,w=page/8;
  assert(K<=w);
  if(mode==0)return walk<K,0>(a,nullptr,n,p,q,w,it);
  if(mode==1)return walk<K,1>(a,nullptr,n,p,q,w,it);
  if(mode==2)return walk<K,1>(b,nullptr,n,p,q,w,it);
  if(mode==3)return walk<K,2>(nullptr,m.pages.data(),n,p,q,w,it);
  return walk<K,2>(nullptr,m.flat.data(),n,p,q,w,it);
}
static void run(int batch,int prefix,int tail,int gap,mt19937& gen){
 Map m(batch,prefix,tail,gap);
 if(env("SCRAMBLE",0)){
   mt19937 prng(env("SEED",3779)+144);
   vector<int> order(prefix);for(int i=0;i<prefix;i++)order[i]=i;shuffle(order.begin(),order.end(),prng);
   auto before=m.pages,aliases=m.flat;
   for(int i=0;i<batch;i++)for(int k=0;k<prefix;k++){
       auto loc=i*(prefix+tail);
       m.pages[loc+k]=before[loc+order[k]];
       m.flat[loc+k]=aliases[loc+order[k]];
   }
 }
 vector<int> widths{0,1,32,128,2048};shuffle(widths.begin(),widths.end(),gen);
 static const char* tag[]={"flat","split","common","table","flat_table"};
 for(int amount:widths){
   if(amount>page/8)continue;
   int reps=max(1,env("SCALE",1)*min(200000,8*1024*1024/max(8,amount*8))/(batch*(prefix+tail)));
   auto f=amount==0?bench<0>:amount==1?bench<1>:amount==32?bench<32>:amount==128?bench<128>:bench<2048>;
   vector<int> modes{0,1,2,3,4};if(env("SCRAMBLE",0))modes={3,4};U reference=0;
   for(int r=-1;r<env("REPEAT",5);r++){
     shuffle(modes.begin(),modes.end(),gen);
     for(int mode:modes){
       rusage a{},b{};getrusage(RUSAGE_SELF,&a);
       U t1=stamp(CLOCK_THREAD_CPUTIME_ID),t0=stamp();
       U digest=f(m,mode,reps);U wall=stamp()-t0,cpu=stamp(CLOCK_THREAD_CPUTIME_ID)-t1;
       getrusage(RUSAGE_SELF,&b);
       if(!reference)reference=digest;
       assert(digest==reference);
       if(r>=0)cout<<page<<","<<batch<<","<<prefix<<","<<tail<<","<<gap<<","<<amount<<","<<r<<","<<tag[mode]<<","<<reps<<","<<reps*batch*(prefix+tail)<<","<<wall<<","<<cpu<<","<<(b.ru_minflt-a.ru_minflt)<<","<<(b.ru_majflt-a.ru_majflt)<<","<<digest<<","<<m.fill<<","<<m.reserved<<","<<m.mapped<<","<<m.first<<","<<m.canon<<"\n";
     }
   }
 }
 cout.flush();
}
int main(int argc,char**argv){
 page=getpagesize();assert(page==16384);
 cout<<"page,batch,prefix,tail,pad,words,trial,mode,reps,visits,wall,cpu,minflt,majflt,check,fill,reserve,map,first,touch\n";
 mt19937 gen(env("SEED",3779));
 for(int i=1;i<argc;i++){
    int n=0,p=0,q=0,g=0;assert(sscanf(argv[i],"%d:%d:%d:%d",&n,&p,&q,&g)==4);run(n,p,q,g,gen);
 }
}

#endif
