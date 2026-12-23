#include "../../frontier/music/decoder.hh"
#include <cstring>
#include <iomanip>
#include <sstream>
namespace fwd {
constexpr int T=40,B=32,N=H*V,RootSeed=90419701;
using Word=array<int,H>;
struct RNG{
 mt19937_64 engine;
 RNG(int lane,int t,int stream){seed_seq s{RootSeed,lane,t,stream};engine.seed(s);}
 double u(){return ldexp(.5+double(engine()>>12),-52);}
};
template<class TData>vector<TData> load(string name,int count){
 ifstream f("work/run."+name,ios::binary);
 int shape[5];f.read((char*)shape,sizeof(shape));
 assert(f&&shape[0]==T&&shape[1]==B&&shape[2]==H&&shape[3]==V&&!shape[4]);
 vector<TData> y(count);f.read((char*)y.data(),sizeof(TData)*y.size());assert(f&&f.get()==EOF);return y;
}
template<typename TData>void push(vector<TData>&dest,const vector<TData>&src){dest.insert(dest.end(),src.begin(),src.end());}
struct PMF{
 vector<double> p=vector<double>(N),lp=p,cdf=p;
 PMF(const float*x){
  for(int h=0;h<H;h++){
   int a=V*h;double m=*max_element(x+a,x+a+V),tot=0;
   for(int j=a;j<a+V;j++)tot+=(p[j]=exp(double(x[j])-m));
   double s=0;
   for(int j=a;j<a+V;j++){
    p[j]/=tot;lp[j]=(double(x[j])-m)-log(tot);cdf[j]=s+=p[j];
   }
   assert(abs(s-1)<1e-12);cdf[a+V-1]=max(1.,s);
  }
 }
 Word draw(RNG&r)const{
  Word x;
  for(int h=0;h<H;h++){
   auto a=cdf.begin()+V*h;
   x[h]=upper_bound(a,a+V,r.u())-a;assert(x[h]>=0&&x[h]<V);
  }
  return x;
 }
 double logprob(const Word&w)const{double s=0;for(int h=0;h<H;h++)s+=lp[h*V+w[h]];return s;}
};
struct PairCorrect{
 const PMF&p,&q;
 const Word&x;
 double logdiff(int i,int n,const Word&a)const{
  double s=0;
  for(int j=i;j<i+n;j++){int k=V*j+a[j];s+=p.lp[k]-q.lp[k];}
  return s;
 }
 Word positive(RNG&g,int&tries)const{
  for(;;){
   tries++;
   Word a=p.draw(g);double l=logdiff(0,H,a);
   if(l>0&&g.u()<-expm1(-l))return a;
  }
 }
 // Generate a replacement only for a child ultimately chosen for replacement.
 void change(int i,int n,RNG&g,Word&y)const{
  assert(logdiff(i,n,x)<0);
  if(n==1){
   double d[V],tot=0;
   for(int j=0;j<V;j++){int a=i*V+j;tot+=max(0.,p.p[a]-q.p[a]);d[j]=tot;}
   assert(tot>0);
   y[i]=upper_bound(d,d+V,g.u()*tot)-d;
   assert(y[i]<V&&y[i]!=x[i]);return;
  }
  int half=n/2,j=i+half;
  double la=logdiff(i,half,x),lb=logdiff(j,half,x);
  if(la>=0){change(j,half,g,y);return;}
  if(lb>=0){change(i,half,g,y);return;}
  // Conditional independent rejection bits on at least one local rejection.
  double u=g.u()*(-expm1(la+lb));
  double first=-expm1(la)*exp(lb),second=-expm1(lb)*exp(la);
  if(u>=first+second){change(i,half,g,y);change(j,half,g,y);return;}
  int l=u<first?i:j,r=u<first?j:i;
  change(l,half,g,y);
  double good=logdiff(l,half,y),bad=logdiff(r,half,x);assert(good>0);
  if(good+bad<=0||g.u()>=(-expm1(-good-bad))/(-expm1(-good)))change(r,half,g,y);
 }
 Word product(RNG&g)const{
  Word y=x;change(0,H,g,y);
  assert(logdiff(0,H,y)>0);return y;
 }
};
struct Sample{int lane,t,start,tries;Word x,a,b;};
struct Batch{
 vector<Word> ids=load<Word>("ids",T*B);
 Vec p=load<float>("p.logits",T*B*N),q=load<float>("w6.logits",T*B*N);
 vector<Sample> panel;
 Reader rd; Ends e{rd};
 Vec input;
 vector<int> tindex;
 void init(){
  vector<int> prior(B*H,V);
  for(int t=0;t<T;t++){
   push(input,e.input(prior,t));
   for(int lane=0;lane<B;lane++){
    int pos=t*B+lane;
    tindex.push_back(pos);
    copy(ids[pos].begin(),ids[pos].end(),prior.begin()+lane*H);
   }
  }
  for(int t=8;t<39;t++)for(int lane=0;lane<B;lane++){
   int pos=t*B+lane;
   PMF P(p.data()+N*pos),Q(q.data()+N*pos);
   RNG draft(lane,t,0),gate(lane,t,1),simple(lane,t,2),structured(lane,t,3);
   Word x=Q.draw(draft);
   if(log(gate.u())<P.logprob(x)-Q.logprob(x))continue;
   PairCorrect c{P,Q,x};int tries=0;Word a=c.positive(simple,tries),b=c.product(structured);
   panel.push_back({lane,t,int(tindex.size()),tries,x,a,b});
   vector<int> extras;
   for(const auto&w:{x,a,b,ids[pos]}){
    extras.insert(extras.end(),w.begin(),w.end());
    tindex.push_back(pos+B);
   }
   push(input,e.input(extras,t+1));
  }
  assert(input.size()==D*tindex.size());
  cerr<<"rejections="<<panel.size()<<" sites="<<(39-8)*B<<" eval_rows="<<tindex.size()<<endl;
 }
 // Last logical row j attends only its own preceding unmodified rows and itself.
 void update(Vec&x,const Layer&l){
  Vec h=l.n1(x),qv=project(h,l.wq),k=project(h,l.wk),v=project(h,l.wv),out(h.size());
  for(int j=0;j<tindex.size();j++){
   int pos=tindex[j],last=pos/B,lane=pos%B;
   auto id=[&](int t){return t==last?j:lane+B*t;};
   for(int a=0;a<D;a+=K){
    auto query=qv.data()+j*D+a;
    float w[T],hi=-INFINITY,total=0;
    for(int t=0;t<=last;t++){
     auto key=k.data()+id(t)*D+a;
     float s=inner_product(query,query+K,key,0.f);
     w[t]=s*.125f;hi=max(hi,w[t]);
    }
    for(int t=0;t<=last;t++)total+=(w[t]=expf(w[t]-hi));
    auto dest=out.data()+j*D+a;
    for(int t=0;t<=last;t++){
     auto value=v.data()+id(t)*D+a;float prob=w[t]/total;
     for(int i=0;i<K;i++)dest[i]+=value[i]*prob;
    }
   }
  }
  auto residual=[&](const Vec&z){for(int j=0;j<x.size();j++)x[j]+=z[j];};
  residual(project(out,l.wo));
  Vec f=project(l.n2(x),l.w1);
  for(float&v:f)v*=.5f*(1+erff(v*.70710678118655f));
  residual(project(f,l.w2,F));
 }
 Vec run(int bits){
  Vec x=input;
  for(int i=0;i<L;i++)update(x,Layer(rd,i,bits));
  auto scores=e.scores(x);
  const Vec&ref=bits?q:p;
  int diff=0;double high=0;
  auto compare=[&](int a,int b){
   for(int j=0;j<N;j++)if(scores[N*a+j]!=ref[N*b+j]){
    diff++;high=max(high,abs(double(scores[N*a+j])-ref[N*b+j]));
   }
  };
  for(int i=0;i<T*B;i++)compare(i,i);
  for(const auto&d:panel)compare(d.start+3,(d.t+1)*B+d.lane);
  cerr<<"bits="<<bits<<" check="<<(T*B+panel.size())*N<<" diff="<<diff<<" max_abs="<<high<<endl;
  assert(diff==0);return scores;
 }
};
struct Eval{
 double ov=0,ind=1,bc=1,se=0;int pass=0,first=0;
 Eval(const PMF&candidate,const PMF&target,int lane,int t,int st){
  for(int h=0;h<H;h++){
   double mass=0,bhat=0;
   for(int j=h*V;j<(h+1)*V;j++){
    mass+=min(candidate.p[j],target.p[j]);
    bhat+=sqrt(candidate.p[j]*target.p[j]);
   }
   ind*=mass;bc*=bhat;
  }
  RNG rng(lane,t,st),coin(lane,t,100+st);double sq=0;
  constexpr int draws=1024;
  for(int d=0;d<draws;d++){
   Word z=candidate.draw(rng);
   double a=exp(min(0.,target.logprob(z)-candidate.logprob(z)));
   ov+=a;sq+=a*a;
   bool hit=coin.u()<a;if(!d)first=hit;pass+=hit;
  }
  ov/=draws;se=sqrt(max(0.,sq/draws-ov*ov)/(draws-1));
 }
};
void process(){
 Batch b;b.init();Vec orig=b.run(0),recomputed=b.run(6);
 cout<<setprecision(10)<<"lane,t,tries,method,source,hamming,est,se,pass,first,ind,bc\n";
 for(auto&s:b.panel){
  PMF stale(orig.data()+s.start*N),same(b.p.data()+(B*s.t+s.lane)*N),staleQ(recomputed.data()+s.start*N);
  for(int side=0;side<2;side++){
   int pos=s.start+1+side;
   PMF target(orig.data()+pos*N),fresh(recomputed.data()+pos*N);
   const Word&correct=side?s.b:s.a;int ham=0;
   for(int i=0;i<H;i++)ham+=s.x[i]!=correct[i];
   for(int src=0;src<4;src++){
    Eval v(src==0?stale:src==1?fresh:src==2?same:staleQ,target,s.lane,s.t,10+src);
    cout<<s.lane<<","<<s.t<<","<<s.tries<<","<<(side?"prod":"joint")<<","<<array<string,4>{"stale","freshQ","same","staleQ"}[src]<<","<<ham<<","<<v.ov<<","<<v.se<<","<<v.pass<<","<<v.first<<","<<v.ind<<","<<v.bc<<"\n";
   }
  }
 }
}
}
int main(){fwd::process();}
