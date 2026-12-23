#pragma once
#include <algorithm>
#include <array>
#include <arm_neon.h>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <memory>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint32_t;
using K=uint64_t;
using B=uint8_t;
using V=uint8x16_t;
using A=uint32x4_t;
static inline void check(bool ok,const char* s){if(!ok)throw runtime_error(s);}
constexpr K INF=~K(0);
constexpr K key(U d,U i){return (K(d)<<32)|i;}
static inline void rd(void* ptr,size_t n){check(fread(ptr,1,n,stdin)==n,"input truncated");}
static inline U get(){U x;rd(&x,4);return x;}
static inline K getkey(){U d=get();U i=get();return key(d,i);}
template<class T>struct Store{
 T*p=nullptr;
 void alloc(U n){check(!posix_memalign((void**)&p,128,n*sizeof(T)),"alloc");}
 ~Store(){free(p);}
 const T&operator[](U i)const{return p[i];}T&operator[](U i){return p[i];}
};
struct Links{U n,id[24];};
static_assert(sizeof(Links)==100);
using Order=vector<K>;
struct Truth{Order pop,best;};
constexpr U EF[3]={16,64,128};
template<int D>
struct Corpus{
 static constexpr bool sift=D==128;
 static constexpr int C=D/2;
 using Row=array<B,D>;using Width=array<B,D>;
 struct Meta{array<B,C> data;U side;U pad;};
 using Prefix=conditional_t<sift,array<B,C>,Meta>;
 using Tail=array<B,C>;
 struct Q{
    Row v,q;U norm,root;array<Truth,3> truth;
 };
 U n,nq,origin;Store<Links>adj;
 Store<Row> full;
 Store<Prefix> high;Store<Tail> tail;Store<U> norms;
 array<U,D> permFull,permSplit;
 alignas(128) Width mx{},width{};
 vector<Q> qs;
 Corpus(){
    check(get()==0x50524531&&get()==D,"format");n=get();nq=get();
    adj.alloc(n);full.alloc(n);high.alloc(n);tail.alloc(n);norms.alloc(n);
    rd(adj.p,n*sizeof(Links));
    vector<Row> raw(n);
    rd(raw.data(),n*D);
    array<U,D> hi{};array<uint64_t,D> sum{},sum2{};
    origin=~0u;
    for(U i=0;i<n;i++){
       U norm=0;
       for(int j=0;j<D;j++){
           U v=raw[i][j];hi[j]=max(hi[j],v);
           sum[j]+=v;sum2[j]+=v*v;norm+=v*v;
       }
       norms[i]=norm;origin=min(origin,norm);
    }
    iota(permFull.begin(),permFull.end(),0);
    auto var=[&](U j){return n*sum2[j]-sum[j]*sum[j];};
    stable_sort(permFull.begin(),permFull.end(),[&](U a,U b){return var(a)>var(b);});
    iota(permSplit.begin(),permSplit.end(),0);
    if constexpr(sift){
       // First 16 byte pairs use decimal residuals, saving 16 norm bits.
       auto e=stable_partition(permSplit.begin(),permSplit.end(),[&](U a){return hi[a]/16+1==10;});
       check(e-permSplit.begin()>=32,"insufficient decimal coordinates");
    }
    for(int j=0;j<D;j++) {
       mx[j]=sift?hi[permSplit[j]]:255;
       width[j]=sift?mx[j]/16+1:16;
    }
    for(U i=0;i<n;i++)pack(raw[i],i);
    qs.resize(nq);
    for(Q& q:qs){
       Row from;rd(&from,D);q.root=get();q.norm=0;
       for(int j=0;j<D;j++){q.v[j]=from[permFull[j]];q.q[j]=from[permSplit[j]];q.norm+=q.v[j]*q.v[j];}
       for(int j=0;j<3;j++){
          auto&t=q.truth[j];t.pop.resize(get());
          for(K&k:t.pop)k=getkey();
          t.best.resize(EF[j]);for(K&k:t.best)k=getkey();
       }
    }
    check(getchar()==EOF,"trailing data");
 }
 inline B* large(U i){
    if constexpr(sift)return high[i].data();
    else return high[i].data.data();
 }
 inline const B* large(U i)const{
    if constexpr(sift)return high[i].data();
    else return high[i].data.data();
 }
 void pack(const Row&x,U id){
    Row h{},r{};U side=0;
    for(int j=0;j<D;j++){
       full[id][j]=x[permFull[j]];
       U y=x[permSplit[j]];
       h[j]=y/width[j];r[j]=y%width[j];side+=h[j]*r[j];
       check(h[j]<16&&r[j]<16,"symbol");
    }
    if constexpr(sift){side=norms[id]-origin;check(side<65536,"norm");}
    else {high[id].side=32*side;high[id].pad=0;}
    auto*prefix=large(id);auto*resid=tail[id].data();
    for(int j=0;j<D;j+=32){
       U span=min(16,(D-j)/2);
       for(U b=0;b<span;b++){
           U a=j+b,c=a+span,pos=j/2+b;
           prefix[pos]=h[a]|(h[c]<<4);
           resid[pos]=(sift&&j==0)?r[a]+10*r[c]+(((side>>b)&1)<<7):r[a]|(r[c]<<4);
       }
    }
 }
 template<int N,bool dot=false>
 static inline U partial(const B* p,const B* q){
    A a=vdupq_n_u32(0),b=a;
    #pragma clang loop unroll_count(4)
    for(int j=0;j<N/32*32;j+=32){
       V u=vld1q_u8(p+j),v=vld1q_u8(p+j+16);
       V x=vld1q_u8(q+j),y=vld1q_u8(q+j+16);
       if constexpr(dot){a=vdotq_u32(a,u,x);b=vdotq_u32(b,v,y);}
       else {V e=vabdq_u8(x,u),f=vabdq_u8(y,v);a=vdotq_u32(a,e,e);b=vdotq_u32(b,f,f);}
    }
    if constexpr((N%32)>=16){
       V u=vld1q_u8(p+N/32*32),x=vld1q_u8(q+N/32*32);
       if constexpr(dot)a=vdotq_u32(a,u,x);
       else {V e=vabdq_u8(u,x);a=vdotq_u32(a,e,e);}
    }
    if constexpr((N%16)==8){
       V u=vcombine_u8(vld1_u8(p+N-8),vdup_n_u8(0));
       V x=vcombine_u8(vld1_u8(q+N-8),vdup_n_u8(0));
       if constexpr(dot)a=vdotq_u32(a,u,x);
       else {V e=vabdq_u8(u,x);a=vdotq_u32(a,e,e);}
    }
    return vaddvq_u32(vaddq_u32(a,b));
 }
 inline U exact(const Q&q,U i)const{return partial<D>(full[i].data(),q.v.data());}
 inline U normed(const Q&q,U i)const{return q.norm+norms[i]-2*partial<D,true>(full[i].data(),q.v.data());}
 struct Part{U bound,carry;};
 inline Part coarse(const Q&q,U i)const{
    A d=vdupq_n_u32(0),c=d;
    const B*p=large(i);
    auto step=[&](V h,int j){
       V a,top;
       if constexpr(sift){
          V w=vld1q_u8(width.data()+j);
          a=vmulq_u8(h,w);
          top=vminq_u8(vld1q_u8(mx.data()+j),vaddq_u8(a,vsubq_u8(w,vdupq_n_u8(1))));
       }else{a=vshlq_n_u8(h,4);top=vorrq_u8(a,vdupq_n_u8(15));}
       V x=vld1q_u8(q.q.data()+j);
       V gap=vabdq_u8(vminq_u8(vmaxq_u8(x,a),top),x);
       d=vdotq_u32(d,gap,gap);
       if constexpr(sift)c=vdotq_u32(c,a,x);
       else {V e=vabdq_u8(x,a);c=vdotq_u32(c,e,e);}
    };
    #pragma clang loop unroll_count(4)
    for(int j=0;j<D/32*32;j+=32){
       V v=vld1q_u8(p+j/2);step(vandq_u8(v,vdupq_n_u8(15)),j);step(vshrq_n_u8(v,4),j+16);
    }
    if constexpr(D%32){
       uint8x8_t v=vld1_u8(p+C-8);step(vcombine_u8(vand_u8(v,vdup_n_u8(15)),vshr_n_u8(v,4)),D-16);
    }
    if constexpr(sift)return {vaddvq_u32(d),q.norm-2*vaddvq_u32(c)+origin};
    else return {vaddvq_u32(d),vaddvq_u32(c)+high[i].side};
 }
 inline U refine(const Q&q,U id,U carry)const{
    const B*p=tail[id].data();
    A a=vdupq_n_u32(0),c=a;
    auto step=[&](V v,int j){
       a=vdotq_u32(a,v,vld1q_u8(q.q.data()+j));
       if constexpr(!sift)c=vdotq_u32(c,v,v);
    };
    if constexpr(sift){
       V pair=vld1q_u8(p),s=vandq_u8(pair,vdupq_n_u8(127));
       // floor(k/10) = floor(103*k/1024) for k in [0,99].
       uint8x8_t coef=vdup_n_u8(103);
       V b=vcombine_u8(vshrn_n_u16(vshrq_n_u16(vmull_u8(vget_low_u8(s),coef),2),8),
                       vshrn_n_u16(vshrq_n_u16(vmull_u8(vget_high_u8(s),coef),2),8));
       step(vmlsq_u8(s,vdupq_n_u8(10),b),0);step(b,16);
       const V weights={1,2,4,8,16,32,64,128,1,2,4,8,16,32,64,128};
       V bits=vandq_u8(vreinterpretq_u8_s8(vshrq_n_s8(vreinterpretq_s8_u8(pair),7)),weights);
       carry+=vaddv_u8(vget_low_u8(bits))+(U(vaddv_u8(vget_high_u8(bits)))<<8);
    }
    #pragma clang loop unroll_count(3)
    for(int j=sift?32:0;j<D/32*32;j+=32){
       V v=vld1q_u8(p+j/2);step(vandq_u8(v,vdupq_n_u8(15)),j);step(vshrq_n_u8(v,4),j+16);
    }
    if constexpr(D%32){
       uint8x8_t v=vld1_u8(p+C-8);step(vcombine_u8(vand_u8(v,vdup_n_u8(15)),vshr_n_u8(v,4)),D-16);
    }
    return carry+vaddvq_u32(c)-2*vaddvq_u32(a);
 }
 void verify()const{
    uint64_t ncmp=0;
    for(U i=0;i<n;i++)for(U j=0;j<3;j++){
       auto&q=qs[(i*77+j)%nq];U d=0;
       for(int k=0;k<D;k++){int x=int(q.v[k])-int(full[i][k]);d+=x*x;}
       auto h=coarse(q,i);
       check(exact(q,i)==d&&normed(q,i)==d&&h.bound<=d&&refine(q,i,h.carry)==d,"score mismatch");
       check(partial<C>(q.v.data(),full[i].data())+partial<C>(q.v.data()+C,full[i].data()+C)==d,"split mismatch");ncmp++;
    }
    fprintf(stderr,"verified dim=%d cases=%llu split bytes %zu+%zu\n",D,(unsigned long long)ncmp,sizeof(Prefix),sizeof(Tail));
 }
};
