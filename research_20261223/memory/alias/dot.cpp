#define ATTENTION
#include "panel.cpp"
#include <arm_neon.h>
static constexpr int H=8,D=128,T=8;
using Half=__fp16;
static_assert(H*D*T*2==16384);
// The same dot-product instructions in all layouts, evaluated before softmax.
static inline float score(const U* k,const float* query){
    float32x4_t a=vdupq_n_f32(0),b=a,c=a,d=a;
    for(int i=0;i<D;i+=16){
       auto x=vreinterpretq_f16_u64(vld1q_u64(k+i/4));
       auto y=vreinterpretq_f16_u64(vld1q_u64(k+i/4+2));
       a=vfmaq_f32(a,vcvt_f32_f16(vget_low_f16(x)),vld1q_f32(query+i));
       b=vfmaq_f32(b,vcvt_high_f32_f16(x),vld1q_f32(query+i+4));
       c=vfmaq_f32(c,vcvt_f32_f16(vget_low_f16(y)),vld1q_f32(query+i+8));
       d=vfmaq_f32(d,vcvt_high_f32_f16(y),vld1q_f32(query+i+12));
    }
    return vaddvq_f32(vaddq_f32(vaddq_f32(a,b),vaddq_f32(c,d)));
}
template<int count,int mode>
__attribute__((noinline)) void dot(const Row* rows,const U*const* ptr,const float* q,float* out,int n,int p,int tail,int order){
   int len=p+tail;
   auto visit=[&](int i,int h,int j){
      const U* pageptr;
      if constexpr(mode==0)pageptr=rows[i].x+size_t(j)*2048;
      else if constexpr(mode==1)pageptr=j<p?rows[i].x+size_t(j)*2048:rows[i].y+size_t(j-p)*2048;
      else pageptr=ptr[i*len+j];
      auto k=pageptr+h*D/4;
      auto query=q+(i*H+h)*D;
      auto dst=out+((i*H+h)*len+j)*count;
      for(int t=0;t<count;t++)dst[t]=score(k+t*H*D/4,query);
   };
   if(order==0){
      for(int h=0;h<H;h++)for(int i=0;i<n;i++)for(int j=0;j<len;j++)visit(i,h,j);
   } else if(order==1){
      for(int i=0;i<n;i++)for(int h=0;h<H;h++)for(int j=0;j<len;j++)visit(i,h,j);
   } else if(order==2){
      for(int h=0;h<H;h++)for(int j=0;j<len;j++)for(int i=0;i<n;i++)visit(i,h,j);
   } else {
      for(int i=0;i<n;i++)for(int j=0;j<len;j++)for(int h=0;h<H;h++)visit(i,h,j);
   }
}
template<int K> static void kernel(Map&m,int mode,int order,const float*q,float*out){
 auto a=m.alias.data(),b=m.common.data();
 int n=m.n,p=m.p,t=m.q;
 if(mode==0)dot<K,0>(a,nullptr,q,out,n,p,t,order);
 else if(mode<=2) dot<K,1>(mode==1?a:b,nullptr,q,out,n,p,t,order);
 else dot<K,2>(nullptr,mode==3?m.pages.data():m.flat.data(),q,out,n,p,t,order);
}
#ifndef COLD
static void run(int n,int p,int tail,int pad,mt19937& gen){
 Map m(n,p,tail,pad);
 vector<float> q(n*H*D);
 for(size_t k=0;k<q.size();k++)q[k]=float(int(scramble(k+1000000)&65535)-32768)/32768;
 vector<int> orders{0,1,2,3};shuffle(orders.begin(),orders.end(),gen);
 for(int count:{1,T}){
    auto f=count==1?kernel<1>:kernel<T>;
    vector<float> out(n*H*(p+tail)*count),ref(out.size());
    vector<int> modes{0,1,2,3,4};char const* labels[]={"flat","split","common","table","flat_table"};
    f(m,2,0,q.data(),ref.data());
    U check=0;
    for(auto x:ref){uint32_t h;memcpy(&h,&x,4);check=check*193+h;}
    for(int order:orders)for(int trial=-1;trial<env("REPEAT",5);trial++){
      shuffle(modes.begin(),modes.end(),gen);
      for(int mode:modes){
        rusage a{},b{};getrusage(RUSAGE_SELF,&a);
        U cpu=stamp(CLOCK_THREAD_CPUTIME_ID),t=stamp();
        f(m,mode,order,q.data(),out.data());
        t=stamp()-t;cpu=stamp(CLOCK_THREAD_CPUTIME_ID)-cpu;
        getrusage(RUSAGE_SELF,&b);
        assert(memcmp(out.data(),ref.data(),out.size()*4)==0);
        if(trial>=0)cout<<n<<","<<p<<","<<tail<<","<<pad<<","<<count<<","<<order<<","<<trial<<","<<labels[mode]<<","<<out.size()<<","<<t<<","<<cpu<<","<<(b.ru_minflt-a.ru_minflt)<<","<<(b.ru_majflt-a.ru_majflt)<<","<<check<<"\n";
      }
    }
    cout.flush();
 }
}
int main(int argc,char**argv){
 page=getpagesize();assert(page==16384);
 cout<<"batch,prefix,tail,pad,count,order,trial,mode,visits,wall,cpu,minflt,majflt,check\n";
 mt19937 gen(env("SEED",17));
 for(int i=1;i<argc;i++){int n,p,q,g;assert(sscanf(argv[i],"%d:%d:%d:%d",&n,&p,&q,&g)==4);run(n,p,q,g,gen);}
}
#endif
