// B6-R. Predict the feeder EA and predicate without seeing the current load,
// actual dependencies, or true outcome. No abstention based on actual coverage.
// Two deliberately clairvoyant controls are named 'oracle' and 'near_oracle'.
#define B6_LIB
#include "predicate.cc"
enum Source{ORACLE,NEAR,LAST,STRIDE,DELTA,LINK,CASCADE,SOURCES};
const char* from[]={"oracle","near_oracle","last","stride","delta","link","cascade"};
enum Feature{REPEAT,CLEAN,VALUE,SITE,ACCESSPC,PEERID,RELATION,REWRITE,MAIN,EXTRA,ONLY_IF,FEATURES};
const char* field[]={"repeat","clean","value","writer","access","peer_id","peer_map","peer_writer","baseline","mixed","fallback"};
struct Data{
 bool valid=false; u64 ea=0;int size=0;
 u64 object()const{return scramble(ea)^(u64(size)<<48);}
};
struct Track{
 int seq=0,done=0;
 Data last;
 u64 delta=0;int stable=0;
};
struct Relation{
 int disp=0,stable=0,width=0;
 void train(u64 d,int size){
    if(d!=u64(int(d))||(d>4096&&d<u64(-4096))){stable=0;return;}
    stable=disp==int(d)&&size==width?min(63,stable+1):1;
    disp=int(d);width=size;
 }
};
struct Vector{
 Data predicted;
 array<int,FEATURES> p;array<u64,MAIN> h{};
 bool fresh=false;
 Vector(){p.fill(-1);}
};
struct Observation{
 int n,category,seq,head;u64 pc;
 bool base,t;
 Data truth;
 array<Vector,SOURCES> x;
};
struct Summary{
 long count=0,miss=0,good=0,bad=0,ea_wins=0,ea_losses=0,new_good=0,new_bad=0;
 void add(int answer,bool t,bool base,bool correct,bool fresh){
   if(answer<0)return;
   count++;miss+=base!=t;
   if(answer==base)return;
   if(answer==t){good++;ea_wins+=correct;new_good+=fresh;}
   else{bad++;ea_losses+=correct;new_bad+=fresh;}
 }
};
struct Memory{
 int delay,start;
 unordered_map<u64,Track> pcs;
 struct Benefit{int8_t b[SOURCES][MAIN][6]{};};
 unordered_map<u64,Benefit> ch;
 unordered_map<u64,State> mem;
 unordered_map<u64,Pair> peer;
 unordered_map<u64,Last> same;
 unordered_map<u64,Relation> rel;
 struct Delta{u64 d=0;int run=0;};
 unordered_map<u64,Delta> seq;
 array<array<unordered_map<u64,Counter>,MAIN>,SOURCES> models;
 array<MemU,1024> ring{};
 int head=0;
 deque<MemU> updates;
 deque<Observation> labels;
 long total=0,err=0,coverage=0,covered_err=0;
 long count[SOURCES]{},correct[SOURCES]{},err_cov[SOURCES]{};
 Summary sums[SOURCES][FEATURES];
 Memory(int d,int f,int):delay(d),start(f){}
 static u64 combo(u64 pc,u64 e){return scramble(pc)^e;}
 template<class F> void for_sources(u64 pc,int pin,F op){
   assert(head-pin<900);
   u64 prior[32]{};int used=0;
   for(int j=1;j<=min(pin,32);j++){
     const auto&x=ring[(pin-j)&1023];
     u64 site=(x.m.pc<<1)+x.m.write;
     // Last visible event of each distinct source memory PC/type.
     int k=0;while(k<used&&prior[k]!=site)k++;
     if(k!=used)continue;
     prior[used++]=site;
     u64 key=combo(pc,site<<1)&~u64(1);
     op(key,x.ea,false);
     if(x.m.known)op(key|1ULL,x.m.value,true);
   }
 }
 void retire(Observation&o){
   auto&s=pcs[o.pc];
   if(o.truth.valid){
     auto t=o.truth;
     for_sources(o.pc,o.head,[&](u64 key,u64 val,bool){
       u64 d=t.ea-val;
       if(d<=4096||d>=u64(-4096)){rel[key].train(d,t.size);return;}
       auto it=rel.find(key);if(it!=rel.end())it->second.stable=0;
     });
     if(s.last.valid){
       u64 d=t.ea-s.last.ea;
       if(s.stable){
         auto&r=seq[combo(o.pc,scramble(s.delta))];
         r.run=r.d==d?min(31,r.run+1):1;r.d=d;
       }
       s.stable=d==s.delta?min(31,s.stable+1):1;s.delta=d;
     }else s.stable=0;
     s.last=t;
     auto id=t.object();
     Last pos{o.n,o.pc,mem[id].version,o.t};
     peer[id].push(pos);same[combo(o.pc,id)]=pos;
   }else{s.stable=0;s.last={};}
   s.done=o.seq;
   auto&benefit=ch[o.pc];
   for(int j=0;j<SOURCES;j++)if(o.x[j].predicted.valid){
     auto&v=o.x[j];
     for(int k=0;k<MAIN;k++){
       if(v.h[k])models[j][k][v.h[k]].add(o.t);
       if(v.p[k]<0||v.p[k]==o.base)continue;
       auto&r=benefit.b[j][k][o.category];
       r=clamp(r+(v.p[k]==o.t?1:-1),-8,15);
     }
   }
 }
 void drain(int n){
   while(!updates.empty()&&updates.front().n+delay<=n){
     auto&x=updates.front();auto&v=mem[x.id];v.mem=x.m;
     if(x.m.write){v.writer=x.m.pc;v.version++;}
     ring[head++ & 1023]=x;updates.pop_front();
   }
   while(!labels.empty()&&labels.front().n+delay<=n){retire(labels.front());labels.pop_front();}
 }
 void query(int j,Observation&o){
   auto&v=o.x[j];Data t=v.predicted;
   if(!t.valid)return;
   u64 obj=t.object();
   auto m=mem.find(obj);if(m==mem.end())return;
   auto &state=m->second;
   auto a=same.find(combo(o.pc,obj));
   auto b=peer.find(obj);
   if(a!=same.end()){
      v.p[REPEAT]=a->second.t;
      if(a->second.version==state.version)v.p[CLEAN]=a->second.t;
   }else v.fresh=true;
   auto collect=[&](int k,u64 arg){
     auto h=combo(o.pc,scramble(arg));v.h[k]=h;
     auto&table=models[j][k];auto it=table.find(h);
     if(it!=table.end())v.p[k]=it->second.guess();
   };
   if(state.mem.known)collect(VALUE,state.mem.value);
   if(state.writer)collect(SITE,state.writer);
   if(state.mem.n>=0)collect(ACCESSPC,(state.mem.pc<<1)|state.mem.write);
   if(b!=peer.end()){
     auto x=b->second.other(o.pc);
     if(x.valid()){
       u64 word=(x.pc<<1)|x.t;
       collect(PEERID,x.pc);collect(RELATION,word);
       collect(REWRITE,word^scramble(x.version!=state.version?state.writer:0));
     }
   }
   auto&benefit=ch[o.pc];int best=3,pick=-1;
   bool extra=false;
   for(int k=0;k<MAIN;k++){
     if(k==PEERID)v.p[MAIN]=pick;
     if(v.p[k]<0)continue;
     int r=benefit.b[j][k][o.category];
     if(r>best){best=r;pick=v.p[k];extra=k>=PEERID;}
   }
   v.p[EXTRA]=pick;v.p[ONLY_IF]=v.p[MAIN]<0?pick:v.p[MAIN];
   (void)extra;
 }
 void observe(const Macro&a,int i,Reference::Guess g,InputLoad origin){
   Observation o{};o.pc=a.pc;o.n=i;o.base=g.pred;o.t=a.taken;o.category=2*g.confidence+g.pred;o.head=head;
   auto&s=pcs[o.pc];o.seq=++s.seq;
   int horizon=o.seq-s.done;
   if(s.last.valid){
     o.x[LAST].predicted=s.last;
     if(s.stable>=2)o.x[STRIDE].predicted={true,s.last.ea+horizon*s.delta,s.last.size};
     if(s.stable){
       u64 ea=s.last.ea,d=s.delta;bool valid=true;
       for(int k=0;k<horizon;k++){
         auto it=seq.find(combo(o.pc,scramble(d)));
         if(it==seq.end()||it->second.run<2){valid=false;break;}
         d=it->second.d;ea+=d;
       }
       if(valid)o.x[DELTA].predicted={true,ea,s.last.size};
     }
   }
   // The two oracle controls get the real feeder. No other path sees it.
   if(origin.valid()&&i-origin.n<=256)o.truth={true,origin.ea,origin.size};
   o.x[ORACLE].predicted=o.truth;
   int best=7;
   for_sources(o.pc,head,[&](u64 key,u64 val,bool){
     auto it=rel.find(key);
     if(it!=rel.end()&&it->second.stable>best){
       auto&r=it->second;best=r.stable;o.x[LINK].predicted={true,val+r.disp,r.width};
     }
     if(o.truth.valid){
       u64 d=o.truth.ea-val;if(d<=4096||d>=u64(-4096))o.x[NEAR].predicted=o.truth;
     }
   });
   for(int k:{STRIDE,LINK,DELTA,LAST})if(o.x[k].predicted.valid){o.x[CASCADE].predicted=o.x[k].predicted;break;}
   auto&benefit=ch[o.pc];
   for(int j=0;j<SOURCES;j++){
     query(j,o);
     auto &v=o.x[j];
     if(i<start||!v.predicted.valid)continue;
     bool ok=o.truth.valid&&o.truth.ea==v.predicted.ea&&o.truth.size==v.predicted.size;
     count[j]++;correct[j]+=ok;err_cov[j]+=ok&&(o.base!=o.t);
     for(int k=0;k<FEATURES;k++){
       if(k<MAIN&&benefit.b[j][k][o.category]<4)continue;
       sums[j][k].add(v.p[k],o.t,o.base,ok,v.fresh&&ok);
     }
   }
   if(i>=start){total++;err+=g.pred!=a.taken;coverage+=o.truth.valid;covered_err+=o.truth.valid&&(g.pred!=a.taken);}
   labels.push_back(o);
 }
 void report(const char*name){
   for(int j=0;j<SOURCES;j++)for(int k=0;k<FEATURES;k++){
     auto s=sums[j][k];
     printf("%s,%s,%s,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,from[j],field[k],total,err,coverage,covered_err,count[j],correct[j],err_cov[j],s.count,s.good,s.bad,s.ea_wins,s.ea_losses,s.new_good,s.new_bad);
   }
 }
};
int main(int argc,char**argv){return run_study<Memory>(argc,argv);}
