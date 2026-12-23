#include <atomic>
#include <algorithm>
#include <vector>
#include <thread>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <array>
#include <cassert>
#include <random>
using namespace std;
using U=uint64_t;
using C=chrono::steady_clock;
struct Layout{int rd,ak,rm=0,am=0;};
constexpr Layout ways[]={{128,384},{128,1},{128,8},{128,129},{128,136},{1,384},{8,384},{1,2},{128,512,0,1},{128,512,0,7},{128,512,0,31},{128,512,7,0},{128,512,7,7},{128,512,15,15},{128,384},{128,512,0,7}};
constexpr int steps[]={0,32,48,56,64,72,80,96,128,144,160,176,192,208,224,256,320,384};
constexpr int warm=192,n=1280,ksteps=size(steps),total=n+warm;
alignas(16384) U page[2048];
alignas(128) atomic<U> start,stop;
template<int d,bool empty> U consume(U*p,Layout l){
 U sum=0;
 for(U i=1;i<=total;i++){
    atomic_ref<U> ready(p[l.rd+((i&l.rm)<<4)]),ack(p[l.ak+((i&l.am)<<4)]);
    U v,x;do{v=ready.load(memory_order_acquire);asm volatile("mov %x0,%x1":"=r"(x):"r"(v));}while(v!=i);
    asm volatile(".rept %c1\nadd %x0,%x0,#1\n.endr\nsub %x0,%x0,#%c1":"+r"(x):"i"(d):"memory");
    if constexpr(empty)ack.store(x,memory_order_release);
    else{
       U value;asm volatile("add %x0,%x1,%x2,lsr #32\nldr %x0,[%x0]":"=r"(value):"r"(p),"r"(x):"memory");
       sum+=value;ack.store(i,memory_order_release);
    }
 }
 return sum;
}
using Fn=U(*)(U*,Layout);
template<size_t... I>constexpr auto choices(index_sequence<I...>){return array<Fn,sizeof...(I)>{consume<steps[I%ksteps],(I>=ksteps)>...};}
constexpr auto fn=choices(make_index_sequence<2*ksteps>{});
struct Job{int k,t;};
int main(){
 mt19937 g(843772);
 puts("trial,base,kind,adds,ns");
 for(int r=0;r<10;r++){
    int base=(g()%32)*16;
    U*p=page+base;start=0;stop=0;
    vector<Job> jobs;
    for(int k=0;k<int(size(ways));k++)for(int j=0;j<ksteps;j++)jobs.push_back({k,j});
    shuffle(jobs.begin(),jobs.end(),g);
    thread peer([&]{
       U a=1;
       for(auto j:jobs){
          while(start.load(memory_order_acquire)!=a){}
          bool emp=j.k>=14;
          U got=fn[emp*ksteps+j.t](p,ways[j.k]);
          assert(got==(emp?0:U(total)*(total+1)/2));
          stop.store(a++,memory_order_release);
       }
    });
    U a=1;
    for(auto j:jobs){
       auto l=ways[j.k];
       fill_n(p,1024,U(0));
       start.store(a,memory_order_release);
       C::time_point t;
       for(U i=1;i<=total;i++){
          atomic_ref<U> ready(p[l.rd+((i&l.rm)<<4)]),ack(p[l.ak+(((i-1)&l.am)<<4)]);
          while(ack.load(memory_order_acquire)!=i-1){}
          if(i==warm+1)t=C::now();
          asm volatile("str %x0,[%1]"::"r"(i),"r"(p):"memory");
          ready.store(i,memory_order_release);
       }
       atomic_ref<U> ack(p[l.ak+((total&l.am)<<4)]);
       while(ack.load(memory_order_acquire)!=total){}
       double elapsed=chrono::duration<double,nano>(C::now()-t).count()/n;
       while(stop.load(memory_order_acquire)!=a){}
       a++;
       printf("%d,%d,%d,%d,%.6f\n",r,base*8,j.k,steps[j.t],elapsed);
    }
    peer.join();fflush(stdout);
 }
}

