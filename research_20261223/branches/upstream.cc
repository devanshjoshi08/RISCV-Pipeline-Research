// B6-U. Screening oracle only. Count improvements in prior-known memory
// operand coverage obtainable by predicting the address of a load that
// generated its address. No direction, timing, or feasible selection claim.
#define B6_LIB
#include "predicate.cc"
struct OriginSet{
 array<int,4> a{};
 void insert(int x){
   if(!x)return;
   for(int j=0;j<4;j++){
     if(a[j]==x)return;
     if(a[j]<x)swap(a[j],x);
   }
 }
 void merge(const OriginSet&r){for(int x:r.a)insert(x);}
};
struct Node{InputLoad load;OriginSet parent;};
struct Path{
 int child=0;
 array<int,7> upstream{};
};
struct Event{
 u64 pc;int n,rank;Path path;
};
struct DeltaStep{u64 d=0;int run=0;};
struct StateEA{
 u64 last=0,delta=0;int stable=0;
 void train(u64 x,u64 key,unordered_map<u64,DeltaStep>&steps){
    if(x&&last){
      u64 d=x-last;
      if(stable){
        auto&z=steps[scramble(key)^scramble(delta)];
        z.run=z.d==d?min(31,z.run+1):1;z.d=d;
      }
      stable=delta==d?min(31,stable+1):1;delta=d;
    }else stable=0;
    last=x;
 }
 int guess(u64 x,int distance,u64 key,const unordered_map<u64,DeltaStep>&steps)const{
    int states=0;
    if(!last)return states;
    if(x==last)states|=1;
    if(stable&&x==last+delta*distance)states|=2;
    if(stable){
       u64 ea=last,d=delta;bool valid=true;
       for(int k=0;k<distance;k++){
          auto it=steps.find(scramble(key)^scramble(d));
          if(it==steps.end()){valid=false;break;}
          d=it->second.d;ea+=d;
       }
       if(valid&&ea==x)states|=4;
    }
    return states;
 }
};
struct Transform{
 bool trained=false;
 u64 page=0,value=0,ea=0;
 void train(const InputLoad&parent,const InputLoad&child){
   trained=true;page=parent.ea;value=parent.value;ea=child.ea;
 }
 int possible(const InputLoad&parent,const InputLoad&child)const{
   if(!trained)return 0;
   int result=0;
   if(ea+parent.ea-page==child.ea)result|=1;
   if(value==parent.value&&ea==child.ea)result|=2;
   for(int i=0;i<=4;i++)if(ea+(parent.value<<i)-(value<<i)==child.ea)result|=4;
   for(int i=1;i<=5;i++)if(ea+(parent.value>>i)-(value>>i)==child.ea)result|=8;
   return result;
 }
};
struct BranchState{
 int serial=0,seen=0;
 array<StateEA,8> state;
};
struct Tally{
 long n=0,miss=0,covered=0,old=0,child=0,reachable=0,extra=0,relation=0,extra_reg=0;
 long direct=0,grand=0,oracle_link=0,oracle_old=0,from_ea=0,from_value=0,from_left=0,from_right=0;
 long extra_old=0,inflight_only=0;
};
struct Upstream{
 int delay,start,width;
 OriginSet reg[256];
 vector<int> at;
 vector<Node> graph={{}};
 deque<MemU> updates;
 deque<Event> labels;
 unordered_map<u64,Mem> history;
 unordered_map<u64,u64> by_pc;
 unordered_map<u64,BranchState> branch;
 unordered_map<u64,Transform> transform;
 unordered_map<u64,DeltaStep> deltas;
 Tally all;unordered_map<u64,Tally> count;
 Upstream(int d,int s,int w):delay(d),start(s),width(w),at(3*s+5){}
 void capture(const Macro&a,const u8*src,int ns,const InputLoad&loaded,bool read){
   OriginSet x;
   for(int j=0;j<ns;j++){
      int r=src[j];if(width&&(!r||r==26))continue;
      x.merge(reg[r]);
   }
   if(read){
     if(loaded.valid()){
       graph.push_back({loaded,x});at.at(loaded.n)=int(graph.size()-1);
       x={};x.insert(at[loaded.n]);
     }else x={};
   }
   for(int j=0;j<a.nout;j++){
     int r=a.dst[j];if(!width&&r==65)continue;
     reg[r]=x;
   }
 }
 Path trace(InputLoad load,int n)const{
   Path p;
   if(!load.valid()||n-load.n>256)return p;
   p.child=at.at(load.n);assert(p.child);
   auto&r=graph[p.child].parent;
   for(int j=0;j<4;j++)p.upstream[j]=r.a[j];
   for(int j=0;j<3;j++)p.upstream[j+4]=graph[r.a[j]].parent.a[0];
   return p;
 }
 static u64 hashpair(const InputLoad&c,const InputLoad&p){return scramble(c.pc)^p.pc;}
 static u64 role(u64 pc,int j){return (pc<<3)+j;}
 void publish(const Event&e){
   auto&b=branch[e.pc];b.seen=e.rank;
   auto&c=graph[e.path.child].load;
   b.state[0].train(c.ea,role(e.pc,0),deltas);
   for(int j=0;j<7;j++){
     int k=e.path.upstream[j];
     const auto&p=graph[k].load;
     b.state[j+1].train(p.ea,role(e.pc,j+1),deltas);
     if(k)transform[hashpair(c,p)].train(p,c);
   }
 }
 void drain(int n){
   while(!updates.empty()&&updates.front().n+delay<=n){
    auto&u=updates.front();
    history[u.id]=u.m;if(!u.m.write)by_pc[u.m.pc]=u.ea;
    updates.pop_front();
   }
   while(!labels.empty()&&labels.front().n+delay<=n){publish(labels.front());labels.pop_front();}
 }
 bool correct_value(const InputLoad&load)const{
    auto it=history.find(load.key());return it!=history.end()&&it->second.known&&it->second.value==load.value;
 }
 bool last_addr(const InputLoad&load)const{
    auto it=by_pc.find(load.pc);return it!=by_pc.end()&&it->second==load.ea;
 }
 void observe(const Macro&a,int i,Reference::Guess g,InputLoad origin){
   auto&b=branch[a.pc];int rank=++b.serial;Path p=trace(origin,i);
   labels.push_back({a.pc,i,rank,p});
   if(i<start)return;
   auto&t=count[a.pc];
   t.n++;
   if(a.taken==g.pred)return;
   t.miss++;
   if(!p.child)return;
   t.covered++;
   int distance=rank-b.seen;
   bool old=correct_value(origin);
   t.old+=old;
   bool self=last_addr(origin)||b.state[0].guess(origin.ea,distance,role(a.pc,0),deltas);
   t.child+=self;
   bool parent=false,direct=false,grand=false,reg_extra=false,oldparent=false,anylink=false;
   int relation=0;
   for(int j=0;j<7;j++){
     auto k=p.upstream[j];if(!k)continue;
     auto&m=graph[k].load;
     bool valid=correct_value(m);
     oldparent|=valid;
     auto it=transform.find(hashpair(origin,m));
     int can=it==transform.end()?0:it->second.possible(m,origin);
     anylink|=can&&valid;
     if(!valid)continue;
     bool seq=b.state[j+1].guess(m.ea,distance,role(a.pc,j+1),deltas);
     bool have=last_addr(m)||seq;
     if(!have)continue;
     parent=true;
     direct|=j<4;grand|=j>=4;
     reg_extra|=seq;
     relation|=can;
   }
   t.reachable+=parent;t.oracle_old+=oldparent;t.oracle_link+=anylink;
   if(self)return;
   t.extra+=parent;t.direct+=direct;t.grand+=grand;
   t.extra_reg+=reg_extra;t.relation+=relation!=0;t.extra_old+=old&&relation!=0;
   t.inflight_only+=old&&!parent&&anylink;
   t.from_ea+=bool(relation&1);t.from_value+=bool(relation&2);t.from_left+=bool(relation&4);t.from_right+=bool(relation&8);
 }
 void report(const char*name){
   auto print=[&](u64 pc,Tally t){
     printf("%s,%llx,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,(unsigned long long)pc,t.n,t.miss,t.covered,t.old,t.child,t.reachable,t.extra,t.relation,t.extra_reg,t.direct,t.grand,t.oracle_link,t.oracle_old,t.from_ea,t.from_value,t.from_left,t.from_right,t.extra_old,t.inflight_only);
   };
   for(auto &[pc,t]:count)print(pc,t);
 }
};
#ifndef UPSTREAM_LIB
int main(int argc,char**argv){return run_study<Upstream>(argc,argv);}
#endif
