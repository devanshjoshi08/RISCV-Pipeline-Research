// B6-P. Stored memory observations old enough to be visible drive address
// projection and direction classification. All prediction methods run before
// attaching the true target, its parent dataflow, or label at this event.
#define UPSTREAM_LIB
#include "upstream.cc"
namespace project {
constexpr int DEPTH=8,TRANS=11,NADDR=4;
enum F{DIRECT_EA,DIRECT_WORD,DIRECT_WRITER,DIRECT_ACCESS,
       UP_EA,UP_WORD,UP_REG,SHADOW_EA,SHADOW_WORD,SHADOW_WRITER,NF};
constexpr int NV=4+7*6;
static int ix(int j,int feature){return j?feature+6*(j-1):feature;}
static int roleof(int k){return k<4?0:(k-4)/6+1;}
static int featureof(int k){return k<4?k:4+(k-4)%6;}
enum Mode{D,P,REG,BASIC,SHADOW,PROJECT_EA,PROJECT_WORD,MIX,NOPROJVAL,FALLBACK,NM};
const char* tags[]={"direct","upstream","register","both","project","project_address","project_value","mixed","no_project_value","fallback"};
struct S{
 long offers=0,wins=0,losses=0,extra=0,wrong=0,correct=0,from_old=0;
};
struct Affine{
 u64 producer=0,consumer=0;
 array<u64,TRANS> intercept{};
 array<int,TRANS> confidence{};
 static u64 input(int k,u64 address,u64 value){
   if(!k)return address;
   if(k<=5)return value<<(k-1);
   return value>>(k-5);
 }
 void train(const InputLoad&c,const InputLoad&p){
    bool same=p.pc==producer&&c.pc==consumer;
    for(int k=0;k<TRANS;k++){
       u64 d=c.ea-input(k,p.ea,p.value);
       confidence[k]=same&&intercept[k]==d?min(31,confidence[k]+1):1;
       intercept[k]=d;
    }
    producer=p.pc;consumer=c.pc;
 }
 u64 infer(u64 pc,u64 child,u64 ea,Mem m)const{
    if(pc!=producer||child!=consumer)return 0;
    int top=1;u64 result=0;
    for(int k=0;k<TRANS;k++)if((!k||m.known)&&confidence[k]>top){
       top=confidence[k];result=intercept[k]+input(k,ea,m.value);
    }
    return result;
 }
};
struct Record{
 Event e;
 bool base=false,truth=false;int bucket=0;
 array<array<u64,NADDR>,DEPTH> options{};
 array<u64,DEPTH> address{},projection{};
 array<int8_t,NV> vote;
 Record(){vote.fill(-1);}
};
struct Site{
 array<InputLoad,DEPTH> prior{};
 array<array<int8_t,NADDR>,DEPTH> trust{};
 array<Affine,DEPTH> relation;
 int8_t choose[NV][6]{};
 int mistakes=0;
};
struct Study:Upstream{
 deque<Record> waiting;
 unordered_map<u64,Site> sites;
 unordered_map<u64,Mem> last_value;
 unordered_map<u64,u64> writer;
 array<unordered_map<u64,Counter>,2> classifier;
 S scores[NM];
 long issued=0,errors=0,monitored=0,coverage=0,offers=0,correct=0,correctmiss=0,extra=0,oldreads=0;
 Study(int d,int s,int w):Upstream(d,s,w){}
 static u64 key(u64 pc,int j,u64 x){return scramble((pc<<3)+j)^x;}
 const InputLoad& load(const Path&p,int j)const{return graph[j?p.upstream[j-1]:p.child].load;}
 void retire(Record&o){
   auto&e=o.e;auto&v=sites[e.pc];auto &p=e.path;
   v.mistakes+=o.base!=o.truth;
   auto&child=load(p,0);
   for(int j=0;j<DEPTH;j++){
      auto&m=load(p,j);
      for(int z=0;z<NADDR;z++)if(o.options[j][z]){
         auto&t=v.trust[j][z];
         t=clamp(t+(o.options[j][z]==m.ea&&m.size==v.prior[j].size?1:-2),-8,15);
      }
      v.prior[j]=m;
      if(!m.valid())continue;
      if(j)v.relation[j].train(child,m);
      if(v.mistakes>=1){
        classifier[0][key(e.pc,j,m.ea)].add(o.truth);
        if(width!=64)classifier[1][key(e.pc,j,m.value)].add(o.truth);
      }
   }
   for(int k=0;k<NV;k++)if(o.vote[k]>=0&&o.vote[k]!=o.base){
      auto&score=v.choose[k][o.bucket];
      score=clamp(score+(o.vote[k]==o.truth?1:-1),-8,15);
   }
   Upstream::publish(e);
 }
 // Writer and last-value tables use only retired observations.
 void drain(int n){
    while(!updates.empty()&&updates.front().n+delay<=n){
       auto&u=updates.front();history[u.id]=u.m;
       if(u.m.write)writer[u.id]=u.m.pc;
       else{by_pc[u.m.pc]=u.ea;last_value[u.m.pc]=u.m;}
       updates.pop_front();
    }
    while(!waiting.empty()&&waiting.front().e.n+delay<=n){retire(waiting.front());waiting.pop_front();}
 }
 Mem old(u64 ea,int size){
    auto it=history.find(scramble(ea)^(u64(size)<<48));return it==history.end()?Mem{}:it->second;
 }
 int lookup(int table,u64 pc,int j,u64 data)const{
    auto &m=classifier.at(table);
    auto it=m.find(key(pc,j,data));return it==m.end()?-1:it->second.guess();
 }
 struct DelayedValue{u64 k;int vote;};
 unordered_map<u64,Counter> writer_model,access_model;
 struct Train{int n;u64 writer_key,access_key;bool t;};
 deque<Train> queue;
 int extra_lookup(const unordered_map<u64,Counter>&m,u64 k)const{
   if(!k)return -1;
   auto it=m.find(k);return it==m.end()?-1:it->second.guess();
 }
 void fetch(Record&o,const Site&v,const BranchState&b,int j){
   const auto&prev=v.prior[j];if(!prev.valid())return;
   u64 pc=o.e.pc;
   const auto&s=b.state[j];
   int distance=o.e.rank-b.seen;
   auto&cand=o.options[j];cand[0]=s.last;
   if(s.stable)cand[1]=s.last+s.delta*distance;
   if(s.stable){
     u64 d=s.delta,ea=s.last;bool ok=true;
     for(int h=0;h<distance;h++){
        auto it=deltas.find(scramble(role(pc,j))^scramble(d));
        if(it==deltas.end()){ok=false;break;}
        d=it->second.d;ea+=d;
     }
     if(ok)cand[2]=ea;
   }
   auto it=by_pc.find(prev.pc);if(it!=by_pc.end())cand[3]=it->second;
   int best=-9;
   for(int z:{2,1,3,0})if(cand[z]&&v.trust[j][z]>best){o.address[j]=cand[z];best=v.trust[j][z];}
   auto ea=o.address[j];if(!ea)return;
   auto m=old(ea,prev.size);oldreads+=o.e.n>=start;
   o.vote[ix(j,j?UP_EA:DIRECT_EA)]=lookup(0,pc,j,ea);
   if(m.known)o.vote[ix(j,j?UP_WORD:DIRECT_WORD)]=lookup(1,pc,j,m.value);
   if(j){
      auto r=last_value.find(prev.pc);
      if(r!=last_value.end()&&r->second.known)o.vote[ix(j,UP_REG)]=lookup(1,pc,j,r->second.value);
      u64 predicted=v.relation[j].infer(prev.pc,v.prior[0].pc,ea,m);
      o.projection[j]=predicted;
      if(!predicted)return;
      ea=predicted;m=old(ea,v.prior[0].size);oldreads+=o.e.n>=start;
      o.vote[ix(j,SHADOW_EA)]=lookup(0,pc,0,ea);
      if(m.known)o.vote[ix(j,SHADOW_WORD)]=lookup(1,pc,0,m.value);
   }else if(m.pc)o.vote[DIRECT_ACCESS]=extra_lookup(access_model,key(pc,0,m.pc));
   auto w=writer.find(scramble(ea)^(u64(v.prior[0].size)<<48));
   if(w!=writer.end())o.vote[ix(j,j?SHADOW_WRITER:DIRECT_WRITER)]=extra_lookup(writer_model,key(pc,0,w->second));
 }
 void observe(const Macro&a,int i,Reference::Guess g,InputLoad origin){
    while(!queue.empty()&&queue.front().n+delay<=i){
       auto q=queue.front();queue.pop_front();
       if(q.writer_key)writer_model[q.writer_key].add(q.t);
       if(q.access_key)access_model[q.access_key].add(q.t);
    }
    auto&b=branch[a.pc];auto&v=sites[a.pc];
    Record o;o.e.pc=a.pc;o.e.n=i;o.e.rank=++b.serial;
    o.base=g.pred;o.bucket=2*g.confidence+g.pred;
    if(v.mistakes>=1)for(int j=0;j<DEPTH;j++)fetch(o,v,b,j);
    int pick[NM],lead[NM];
    fill_n(pick,NM,-1);fill_n(lead,NM,3);
    for(int k=0;k<NV;k++)if(o.vote[k]>=0){
       int f=featureof(k);bool d=f<=DIRECT_ACCESS,sh=f>=SHADOW_EA,u=!d&&!sh;
       bool use[NM]={d,u,f==UP_REG,d||u,sh,f==SHADOW_EA,f==SHADOW_WORD,true,f!=SHADOW_WORD,false};
       int c=v.choose[k][o.bucket];
       for(int m=0;m<NM;m++)if(use[m]&&c>lead[m]){pick[m]=k;lead[m]=c;}
    }
    pick[FALLBACK]=pick[BASIC]>=0?pick[BASIC]:pick[SHADOW];
    // Attach supervision after the simulated prediction. State is updated
    // no sooner than i+delay, using previous visible writer/access metadata.
    o.truth=a.taken;o.e.path=trace(origin,i);
    auto&child=load(o.e.path,0);
    if(child.valid()){
       auto w=writer.find(child.key());auto m=old(child.ea,child.size);
       queue.push_back({i,w==writer.end()?0:key(a.pc,0,w->second),m.pc?key(a.pc,0,m.pc):0,o.truth});
    }
    if(i>=start){
       issued++;errors+=o.base!=o.truth;coverage+=child.valid();monitored+=v.mistakes>=1;
       bool direct=child.valid()&&o.address[0]==child.ea;
       bool proj=false,possible=false;
       for(int j=1;j<DEPTH;j++){possible|=o.projection[j]!=0;proj|=child.valid()&&o.projection[j]==child.ea;}
       offers+=possible;correct+=proj;correctmiss+=proj&&o.base!=o.truth;extra+=proj&&!direct&&o.base!=o.truth;
       for(int m=0;m<NM;m++)if(pick[m]>=0){
          int k=pick[m],j=roleof(k);auto&s=scores[m];s.offers++;
          if(o.vote[k]==o.base)continue;
          bool good=o.vote[k]==o.truth;s.wins+=good;s.losses+=!good;
          bool sh=featureof(k)>=SHADOW_EA;
          if(sh){
             bool right=child.valid()&&o.projection[j]==child.ea;
             s.correct+=right&&good;s.wrong+=!right&&!good;s.extra+=right&&good&&!direct;
             s.from_old+=good&&featureof(k)==SHADOW_WORD;
          }
       }
    }
    waiting.push_back(o);
 }
 void report(const char*name){
    for(int k=0;k<NM;k++){
       auto&s=scores[k];
       printf("%s,%s,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,tags[k],issued,errors,coverage,monitored,oldreads,offers,correct,correctmiss,extra,s.offers,s.wins,s.losses,s.correct,s.wrong,s.extra,s.from_old);
    }
 }
};
}
int main(int argc,char**argv){return run_study<project::Study>(argc,argv);}
