#include "../frontier/cut/model.hh"
#include <list>
using namespace cut;using namespace std;
struct Buffer{
 int n;list<U> q;unordered_map<U,list<U>::iterator> index;
 explicit Buffer(int cap):n(cap){}
 bool pop(U line){
  auto it=index.find(line);if(it==index.end())return false;
  q.erase(it->second);index.erase(it);return true;
 }
 void add(U line){
  assert(!index.count(line));
  if(q.size()>=n){index.erase(q.front());q.pop_front();}
  q.push_back(line);index[line]=std::prev(q.end());
 }
};
struct Meta{
 U read=0,valid=0,dirty=0,finalWord=0,firstWord=0,early=0;
 int epoch=0,retired=0;bool evicted=false;
};
struct L1{
 struct Way{U line=~U(0);int time=0;};array<array<Way,8>,64> rows{};
 unordered_map<U,Meta> state;
 int evictions=0;
 Buffer victim{32},wide{128};
 struct Hit{bool miss,victim,wide;Meta old;};
 Hit touch(U a,int width,bool wr,int i){
  U l=a>>6;auto&row=rows[l&63];Way*w=&row[0];
  for(auto&z:row){if(z.line==l){w=&z;break;}if(z.time<w->time)w=&z;}
  auto&m=state[l];Hit hit{w->line!=l,false,false,{}};
  if(hit.miss){
   hit.old=m;hit.victim=victim.pop(l);hit.wide=wide.pop(l);
   if(w->time){
    victim.add(w->line);wide.add(w->line);auto&d=state.at(w->line);
    d.evicted=true;d.retired=++evictions;
   }
   w->line=l;m=Meta{};m.epoch=i;
  }
  w->time=i;assert(width>0&&width<=64);
  U mask=(width==64?~U(0):(U(1)<<width)-1)<<(a&63);
  U word=U(255)<<(a&56);
  if(!wr){m.valid|=mask;m.read|=mask;if(!m.firstWord)m.firstWord=word;}
  else {m.valid&=~mask;m.dirty|=mask;}
  m.finalWord=word;
  return hit;
 }
};
struct Value{U v;int width,done;};
int main(int argc,char**argv){
 assert(argc==3);int n=1800000,warm=600000;
 bool intel=string(argv[1]).ends_with(".zstprefix");
 Graph g(n,384,6,10,2);g.read(argv[1],intel,false);L1 l1;
 unique_ptr<v2::Stream> x;unique_ptr<Source> a;
 if(intel)x=make_unique<v2::Stream>(argv[1]);else a=make_unique<Source>(argv[1]);
 unordered_map<U,Value> mem,pcValue;
 vector<unsigned> selected(n+1);long seen[20][3]{};
 for(int i=1;i<=n;i++){
   auto&r=g.recs[i];U ld=0,st=0,val=0;int w=0,z=0;bool scalar=false;
   if(intel){
    auto&v=x->next();assert(v.pc()==r.pc);
    ld=v.address(0);st=v.address(4);w=v.size(0);z=v.size(4);
    scalar=ld&&w<=8;if(scalar)val=v.read(128,w);
   }else{
    Rec v;assert(a->read(v)&&v.pc==r.pc);
    if(v.kind==1){ld=v.ea;w=v.size;scalar=v.scalarload();if(scalar)val=v.v[0].lo;}
    if(v.kind==2){st=v.ea;z=v.size;}
   }
   if(ld){
    auto h=l1.touch(ld,w,false,i);assert(h.miss==(r.lat>4));
    if(i>warm&&h.miss){
      auto&b=h.old;bool old=b.evicted;
      int issue=g.times[i].ren+2;for(int j=0;j<r.parents;j++)issue=max(issue,g.times[r.producer[j]].done);
      U mask=(w==64?~U(0):(U(1)<<w)-1)<<(ld&63);
      bool fits=(ld&63)+w<=64;
      auto full=[&](U bits){return fits&&(bits&mask)==mask;};
      bool valid=old&&full(b.valid),written=old&&bool(b.dirty&mask),sibling=valid&&bool(b.dirty&~mask)&&!written;
      bool match=scalar&&mem.count(ld)&&mem.at(ld).width==w&&mem.at(ld).v==val&&mem.at(ld).done<issue;
      bool pc=scalar&&pcValue.count(r.pc)&&pcValue.at(r.pc).width==w&&pcValue.at(r.pc).v==val&&pcValue.at(r.pc).done<issue;
      bool methods[]={true,old,valid,valid&&b.dirty==0,sibling,old&&full(b.read)&&!valid,match,match&&!valid,pc,h.victim,h.wide,h.wide&&full(b.finalWord),h.wide&&full(b.firstWord),valid&&h.wide,valid&&!h.victim&&!pc,match&&!h.victim&&!pc,h.victim||pc,h.victim||pc||valid,h.victim||pc||match,h.victim||pc||valid||match};
      int level=(r.lat==13?0:r.lat==42?1:2);
      for(int k=0;k<20;k++){selected[i]|=int(methods[k])<<k;seen[k][level]+=methods[k];}
    }
    if(scalar)mem[ld]=pcValue[r.pc]={val,w,g.times[i].done};
   }
   if(st&&(!ld||(st>>6)!=(ld>>6))){
    auto h=l1.touch(st,z,true,i);assert(h.miss||!r.rfoDelay);
   }else if(st)l1.touch(st,z,true,i);
 }
 int orig=g.times[n].ret-g.times[warm].ret;
 vector<Time> t(n+1);
 for(int k=0;k<20;k++){
    int delta=0;
    if(seen[k][0]+seen[k][1]+seen[k][2]){
     for(int i=1;i<=n;i++){
       auto&l=g.recs[i].lat;auto saved=l;
       if(selected[i]&(1u<<k))l=4;
       t[i]=g.step(i,t);l=saved;
     }
     delta=orig-(t[n].ret-t[warm].ret);
    }
    cout<<argv[2]<<','<<intel<<','<<k;
    for(auto v:seen[k])cout<<','<<v;
    cout<<','<<orig<<','<<delta<<'\n';
 }
}
