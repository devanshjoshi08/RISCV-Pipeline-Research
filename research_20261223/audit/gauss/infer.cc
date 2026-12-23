#include "net.hh"
#include <bit>
#include <numeric>
using namespace push;
using clock_ns=chrono::steady_clock;
static long long tick(){return chrono::duration_cast<chrono::nanoseconds>(clock_ns::now().time_since_epoch()).count();}
struct RNG{
 mt19937_64 r;
 normal_distribution<double> normal;
 double coin(){return ldexp(double(r()>>12)+0.5,-52);} // interior values
 State noise(){State x;for(auto& v:x)v=normal(r);return x;}
};
static double dot(const State&a,const State&b){return inner_product(a.begin(),a.end(),b.begin(),0.);}
struct Step{
 double sig,c0,ct,inv,eps;
 State clean(const State& x,const Eps&e)const{
  State y;for(int j=0;j<M;j++)y[j]=clamp((x[j]-eps*e[j])*inv,-1.,1.);return y;
 }
 State mean(const State& x,const State& y)const{
  State m;for(int j=0;j<M;j++)m[j]=ct*x[j]+c0*y[j];return m;
 }
 State draw(const State&m,RNG&r)const{
  if(!sig)return m;auto z=r.noise();for(int j=0;j<M;j++)z[j]=m[j]+sig*z[j];return z;
 }
};
Step steps[S];
void init(){
 auto abar=[](int t){double c=cos(((t/100.+.008)/1.008)*acos(-1.)/2);return c*c;};
 double last=1;
 for(int t=0;t<S;t++){
  const double beta=min(1.-abar(t+1)/abar(t),.999),a=1.-beta,A=last*a;
  steps[t]={sqrt(beta*(1-last)/(1-A)),sqrt(last)*beta/(1-A),sqrt(a)*(1-last)/(1-A),1/sqrt(A),sqrt(1-A)};
  last=A;
 }
 assert(!steps[0].sig);
}
struct Row{
 State q,p,delta,w;
 double lz,lr,d2,s;
 double setup(const State& x,double sig,double carry){
  s=sig;lz=carry;
  for(int j=0;j<M;j++){delta[j]=(p[j]-q[j])/s;w[j]=(x[j]-q[j])/s;}
  d2=dot(delta,delta);lr=dot(w,delta)-d2*.5;
  return min(0.,lr+carry);
 }
 State reflected(const State&x)const{
  assert(d2>0&&lr<0);
  State y;for(int j=0;j<M;j++)y[j]=x[j]+(-2.*s*lr/d2)*delta[j];return y;
 }
 bool collapsed(RNG& gen,bool two)const{
  if(lr>=lz)return false;
  if(lz==0)return true;
  const double u=gen.coin(),z=exp(lz);
  if(!two)return u<z*(-expm1(lr-lz))/(-expm1(lr+lz));
  const double g1=z*(-expm1(lr))/(-expm1(lr+lz));
  if(!(u<g1))return false;
  return (u/g1)<(-expm1(lr-lz))/(-expm1(lr));
 }
 bool cdf(RNG&gen,State&y)const{
  if(d2==0.)return false;
  double z=exp(lz),d=sqrt(d2),a=.5*d-lz/d;
  auto tail=[](double t){return .5*erfc(t*.7071067811865475244);};
  auto excess=[&](double u){return max(z*tail(u-d)-tail(u),0.);};
  double extra=excess(a);
  if(gen.coin()>=extra/(extra-expm1(lz)))return false;
  double wanted=gen.coin()*extra,lo=a,hi=max(a+10,d+12);
  for(int j=0;j<55;j++){
   double middle=.5*(lo+hi);
   if(excess(middle)>wanted)lo=middle;else hi=middle;
  }
  State eta=gen.noise();double wnew=(.5*(lo+hi)-dot(delta,eta)/d)/d;
  for(int j=0;j<M;j++)y[j]=q[j]+s*(eta[j]+wnew*delta[j]);
  return true;
 }
 bool rejection(RNG&gen,State&y,int&tries)const{
  for(;;){
   ++tries;
   if(log(gen.coin())>=lz)return false;
   auto eta=gen.noise();
   double val=lz+dot(delta,eta)+.5*d2;
   if(val>0&&gen.coin()<-expm1(-val)){
    for(int j=0;j<M;j++)y[j]=p[j]+s*eta[j];return true;
   }
  }
 }
};
enum Mode {Seq,Token,Collapse,Lazy,CDF,Stop};
const char* names[]={"seq","token","collapse","lazy","cdf","stop"};
struct Job {int id,seed,width,eps;Mode mode;};
struct Stats {
 long long prep=0,model=0,verify=0,total=0;
 int calls=0,rows=0,corrections=0,backward=0,tries=0,accepted=0;
 uint64_t hash=0;double sq=0;
 void emit(const State&a){
  for(double v:a){
   assert(isfinite(v));hash=(hash^bit_cast<uint64_t>(v))*1099511628211ULL;sq+=v*v;
  }
 }
 void write(Job j)const{
  printf("%d,%d,%d,%d,%s,%lld,%lld,%lld,%lld,%d,%d,%d,%d,%d,%d,%.10g,%016llx\n",j.id,j.seed,j.width,j.eps,names[j.mode],prep,model,verify,total,calls,rows,corrections,backward,tries,accepted,sq,(unsigned long long)hash);fflush(stdout);
 }
};
Stats run(Net& net,Job job){
 auto start=tick();
 Stats z;RNG gen{mt19937_64(job.seed),{}};
 net.prepare(job.id);z.prep=tick()-start;
 int t=S-1;
 State x[MaxBatch+1],anchor{},clean[MaxBatch];Eps prior{},pred[MaxBatch];int times[MaxBatch];Row rows[MaxBatch];
 x[0]=gen.noise();
 while(t>=0){
  int m=min(t,job.width);assert(m+1<=MaxBatch);
  for(int i=0;i<=m;i++){
   times[i]=t-i;if(i==m)break;
   auto& step=steps[t-i];
   State guess=job.eps?step.clean(x[i],prior):anchor;
   rows[i].q=step.mean(x[i],guess);x[i+1]=step.draw(rows[i].q,gen);
  }
  auto b=tick();
  net.forward(x,times,m+1,pred);
  auto v=tick();z.model+=v-b;z.calls++;z.rows+=m+1;
  double carry=0;
  for(int i=0;i<=m;i++){
   auto& step=steps[t-i];clean[i]=step.clean(x[i],pred[i]);
   rows[i].p=step.mean(x[i],clean[i]);
   if(i<m)carry=rows[i].setup(x[i+1],step.sig,carry);
  }
  State out;int chosen=m;
  if(job.mode==Token){
   for(int i=0;i<m;i++){
    if(log(gen.coin())>=rows[i].lr){chosen=i;out=rows[i].reflected(x[i+1]);break;}
   }
  }else if(m&&log(gen.coin())>=carry){
   chosen=-1;
   for(int i=m-1;i>=0;--i){
    z.backward++;
    auto&r=rows[i];assert(r.lr+r.lz<0);
    if(r.lz==0)out=r.reflected(x[i+1]);
    else if(job.mode==CDF){if(!r.cdf(gen,out))continue;}
    else if(job.mode==Stop){if(!r.rejection(gen,out,z.tries))continue;}
    else {if(!r.collapsed(gen,job.mode==Lazy))continue;out=r.reflected(x[i+1]);}
    chosen=i;break;
   }
   assert(chosen>=0);
  }
  if(chosen==m)out=steps[t-m].draw(rows[m].p,gen);else z.corrections++;
  z.verify+=tick()-v;
  z.accepted+=chosen;anchor=clean[chosen];prior=pred[chosen];
  for(int i=1;i<=chosen;i++)z.emit(x[i]);z.emit(out);
  x[0]=out;t-=chosen+1;
 }
 z.total=tick()-start;
 assert(z.accepted+z.calls==100);
 return z;
}
int main(int argc,char**argv){
 init();Net net;mt19937 order(321);
 printf("id,seed,width,eps,mode,prep_ns,model_ns,verify_ns,total_ns,calls,rows,corrections,backtrack,tries,accepted,sq,hash\n");
 auto warm=run(net,Job{31,17,0,0,Seq});
 if(argc==1){
  for(int id:{0,1,2}){
   int s=1031+771*id;
   vector<Job> panel={{id,s,0,0,Seq}};
   for(int eps:{0,1})for(int m:{1,2,4,8})panel.push_back({id,s,m,eps,Collapse});
   shuffle(panel.begin(),panel.end(),order);
   for(auto j:panel)run(net,j).write(j);
  }
 }else{
  int w=atoi(argv[1]),eps=atoi(argv[2]);
  for(int id:{3,7,11,15,19,23,27,31}){
   int s=1031+771*id;
   vector<Job> panel={{id,s,0,0,Seq}};
   for(auto mode:{Token,Collapse,Lazy,CDF,Stop})panel.push_back({id,s,w,eps,mode});
   shuffle(panel.begin(),panel.end(),order);
   uint64_t control=0;
   for(auto j:panel){
    Stats z=run(net,j);z.write(j);
    if(j.mode==Lazy||j.mode==Collapse){if(control)assert(control==z.hash);control=z.hash;}
   }
  }
 }
}
