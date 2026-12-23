#pragma once
// B22. A packed row represents eight consecutive pre-update folded states.
// Only predictor folds are represented. PC, path, SC and rename state are not.
namespace archive {
constexpr int K=8,C=128,S=17,A=83,D=28,H=1000,R=(C+K-2)/K+1;
constexpr int width[]={23,13,14},len[]={3,5,7,9,11,13,16,19,22,26,31,36,43,50,60,70,83,98,116,136,161,190,225,265,369,515,718,1000};
constexpr int base=5*A+(D-S)*50,step=5*(D-S+1),bits=base+step*(K-1);
static_assert(R==17&&base==965&&bits==1385);
using State=std::array<std::array<unsigned,3>,D>;
inline unsigned rot(unsigned x,int by,int w){
 int amount=by%w;if(amount<0)amount+=w;
 return ((x<<amount)|(x>>(w-amount)))&((1u<<w)-1);
}
struct Packed{
 unsigned long long val[(bits+63)/64]{};
 unsigned read(int bit,int len)const{
   assert(0<=bit&&bit+len<=bits);
   auto x=val[bit>>6]>>(bit&63);
   if((bit&63)+len>64)x|=val[(bit>>6)+1]<<(64-(bit&63));
   return unsigned(x)&((1u<<len)-1);
 }
 void write(int bit,int len,unsigned x){
   assert(0<=bit&&bit+len<=bits&&x<(1u<<len));
   auto q=bit>>6,s=bit&63;auto mask=(1ull<<len)-1;
   val[q]=(val[q]&~(mask<<s))|(static_cast<unsigned long long>(x)<<s);
   if(s+len>64)val[q+1]=(val[q+1]&~(mask>>(64-s)))|(x>>(64-s));
 }
 template<class GET>void anchor(const State&F,GET prior){
    int off=0;
    for(int h=0;h<A;h++){write(off,5,prior(h));off+=5;}
    for(int j=S;j<D;j++)for(int p=0;p<3;p++){write(off,width[p],F[j][p]);off+=width[p];}
    assert(off==base);
 }
 template<class GET>void append(int lane,unsigned z,GET prior){
    assert(0<=lane&&lane<K-1);int off=base+step*lane;
    write(off,5,z);off+=5;
    for(int j=S;j<D;j++){write(off,5,prior(len[j]-1));off+=5;}
    assert(off==base+step*(lane+1));
 }
 State recover(int d)const{
    assert(0<=d&&d<K);State out{};
    // Reference software; direct per-bit XOR reductions in hardware.
    std::array<unsigned,3> accum{};
    int j=0;
    for(int i=0;i<A;i++){
       unsigned z=i<d?read(base+(d-i-1)*step,5):read((i-d)*5,5);
       for(int p=0;p<3;p++)accum[p]^=rot(z,5*i,width[p]);
       if(i+1==len[j])out[j++]=accum;
    }
    assert(j==S);int off=5*A;
    for(;j<D;j++)for(int p=0;p<3;p++){
       int w=width[p];unsigned f=read(off,w);off+=w;
       for(int i=0;i<d;i++){
          int q=base+i*step;
          f^=rot(read(q,5),-5*(i+1),w);
          f^=rot(read(q+5*(j-S+1),5),5*(len[j]-i-1),w);
       }
       out[j][p]=rot(f,5*d,w);
    }
    assert(off==base);return out;
 }
};
struct File{
 Packed row[R];
 template<class GET>void record(int t,const State&F,GET prior,unsigned token){
    auto&r=row[(t/K)%R];
    if(!(t%K))r.anchor(F,prior);
    if((t%K)<K-1)r.append(t%K,token,prior);
 }
 State read(int t)const{return row[(t/K)%R].recover(t%K);}
};
inline State save(const cbp_hist_t&h){
 State s;
 for(int i=0;i<D;i++){
   assert(m[i+1]==len[i]*5);
   s[i][0]=h.ch_i[i+1].comp;
   for(int p=1;p<=2;p++)s[i][p]=h.ch_t[p-1][i+1].comp;
 }
 return s;
}
inline unsigned reverse(unsigned code){
 unsigned out=0;for(int i=0;i<5;i++)out|=((code>>i)&1)<<(4-i);
 return out;
}
struct Trace{
 File f;std::array<State,C> check;std::array<unsigned,H+C> raw{};
 int steps=0,reads=0;
 void record(const cbp_hist_t&h,u64 pc,bool y,u64 next){
   unsigned token=reverse((pc>>2)^(pc>>4)^(pc>>6)^(next>>1)^y);
   int t=steps++;
   auto get=[&](int age){return age>=t?0u:raw[(t-age-1)%(H+C)];};
   auto F=save(h);check[t%C]=F;
   f.record(t,F,get,token);raw[t%(H+C)]=token;
   // Fetch the oldest admissible snapshot when wrapping, otherwise
   // alternate current and pseudorandom ages independent of labels.
   if(t<64||t%127==0||t%997==0){
      int count=std::min(t+1,C);
      int age=t%997==0?count-1:t%2?0:scramble(t)%count;
      assert(f.read(t-age)==check[(t-age)%C]);reads++;
   }
 }
 void emit(const char*name){
   fprintf(stderr,"\nPACKED,%s,%d,%d,%d\n",name,steps,reads,reads*D*3);
 }
};
inline Trace audit;
}
