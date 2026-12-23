#include "../frontier/cut/model.hh"
#include <deque>
using namespace cut;using namespace std;
struct Window {int i;U val;int ready;bool writer;};
struct AddressState{std::vector<Window> items;int last=0,head=0;};
struct Last{U latest=0,delta=0;int count=0;};
struct Stats{long count=0,raw=0,ready=0,timely=0,direct=0,exact=0,load=0,loadDirect=0,extra=0,xDirect=0,xStride=0,both=0,valid=0;};
int main(int argc,char**argv){
 assert(argc==3);int n=1800000,warm=600000;
 bool intel=string(argv[1]).ends_with(".zstprefix");
 Graph g(n,384,6,10,2);g.read(argv[1],intel,false);
 unordered_map<U,AddressState> state;
 unordered_map<U,Last> prior;
 unique_ptr<v2::Stream> x;unique_ptr<Source> a;
 if(intel)x=make_unique<v2::Stream>(argv[1]);else a=make_unique<Source>(argv[1]);
 U values[Regs]{};bool live[Regs]{}; Stats stats[4]{};
 long stores=0,words=0,loads=0;
 vector<unsigned> choices(n+1);
 vector<int> addrReady(n+1),prevLine(2*n+2);
 long counters[3][20]{};
 for(int i=1;i<=n;i++){
  auto&r=g.recs[i];U pc=r.pc;
  U ld=0,st=0;int lsize=0,ssize=0;
  U lval[8]{},sval[8]{};int lc=0,sc=0;
  if(intel){
   auto&v=x->next();assert(v.pc()==pc);
   if((ld=v.address(0))){
    lsize=v.size(0);assert(lsize<=64);
    for(int j=0;j+8<=lsize;j+=8)lval[lc++]=v.read(128+j);
   }
   if((st=v.address(4))){
    ssize=v.size(4);assert(ssize<=64);
    for(int j=0;j+8<=ssize;j+=8)sval[sc++]=v.read(384+j);
   }
  }else{
   Rec z;assert(a->read(z)&&z.pc==pc);
   if(z.kind==1){
    ld=z.ea;lsize=z.size;int lanes=z.nout-z.upd;
    if(lanes==1||lanes==2){
     for(int j=0;j<z.nout;j++){
      if(z.upd&&z.nin&&z.out[j]==z.in[0])continue;
      if(z.size==8*lanes&&z.out[j]<31)lval[lc++]=z.v[j].lo;
     }
    }
   }
   if(z.kind==2){
    st=z.ea;ssize=z.size;int start=1+z.offset;
    if(ssize==8*(z.nin-start)&&z.nin-start<=2){
     for(int j=start;j<z.nin;j++)if(z.in[j]<31&&live[z.in[j]])sval[sc++]=values[z.in[j]];
    }
   }
   for(int j=0;j<z.nout;j++){int q=z.out[j];values[q]=z.v[j].lo;live[q]=true;}
  }
  if(ld||st){
   int issue=g.times[i].ren+2;
   for(int k=0;k<r.parents;k++)issue=max(issue,g.times[r.producer[k]].done);
   addrReady[i]=issue+1;
  }
  if(ld){
   auto &prev=prior[pc];bool stride=false;
   if(prev.count>=2)for(int k=1;k<=8;k++)stride|=((prev.latest+k*prev.delta)>>6)==(ld>>6);
   prev.delta=ld-prev.latest;prev.latest=ld;prev.count++;
   if(i>warm){
    loads++;
    if(r.lat>4){
     int issue=g.times[i].ren+2;
     for(int k=0;k<r.parents;k++)issue=max(issue,g.times[r.producer[k]].done);
     U line=ld>>6;
     int last=state[line].last;
     bool reach=false,possible=false,fromLoad=false;
     for(int shift=-4;shift<=4&&!fromLoad;shift++)if(shift){
       auto it=state.find(line-shift);if(it==state.end())continue;
       for(int o=it->second.head;(o>>1)>last&&i-(o>>1)<=2048;o=prevLine[o]){ int j=o>>1;
        possible=true;
        if(addrReady[j]+r.lat<=issue){
         reach=true;fromLoad|=g.recs[j].lat>=4;
         if(fromLoad)break;
        }
       }
     }
     bool raw=false,ready=false,timely=false,direct=false,exact=false,load=false,loadDirect=false;
     bool srcNear=false,first=false,recent=false,unique=false;
     int offsets=0;
     for(int shift=-1;shift<=4;shift++){
      auto it=state.find(line-shift);if(it==state.end())continue;
      for(auto&v:it->second.items){
       if(v.i<=last||i-v.i>2048)continue;
       int lead=issue-v.ready;
       bool fit=lead>=r.lat;
       if(v.writer){
        raw=true;ready|=lead>0;timely|=fit;direct|=fit&&!shift;exact|=fit&&v.val==ld;
       }else{
        load|=fit;loadDirect|=fit&&!shift;
        if(fit){offsets|=1<<(shift+1);first|=!last;recent|=i-v.i<=256;}
       }
      }
     }
     bool extra=timely&&!load&&!stride;
     auto&t=stats[r.lat==13?1:r.lat==42?2:3];t.count++;t.raw+=raw;t.ready+=ready;t.timely+=timely;t.direct+=direct;t.exact+=exact;
     t.load+=load;t.loadDirect+=loadDirect;t.extra+=extra;t.xDirect+=extra&&direct;t.xStride+=stride;t.both+=load&&timely;t.valid+=timely&&!load;
     bool residual=load&&!stride&&!reach;
     bool strict=load&&!stride&&!possible;
     bool obs[]={load,loadDirect,reach,possible,stride,residual,strict,residual&&loadDirect,residual&&recent,residual&&first,strict&&loadDirect,strict&&!loadDirect,reach||stride,reach||stride||load,load&&!reach,load&&!possible};
     int z=(r.lat==13?0:r.lat==42?1:2);
     for(int k=0;k<16;k++){counters[z][k]+=obs[k];choices[i]|=int(obs[k])<<k;}
     counters[z][16]++;
    }
   }
   prevLine[2*i]=state[ld>>6].head;state[ld>>6].head=2*i;state[ld>>6].last=i;
  }
  if(st){
   if(i>warm){stores++;words+=sc;}
   prevLine[2*i+1]=state[st>>6].head;state[st>>6].head=2*i+1;state[st>>6].last=i;
  }
  auto add=[&](U val,bool writer){
   if(val<4096)return;
   auto&q=state[val>>6].items;
   if(q.size()>32&&q.front().i+2048<i)q.erase(q.begin(),find_if(q.begin(),q.end(),[&](auto&v){return v.i+2048>=i;}));
   q.push_back({i,val,g.times[i].done+1,writer});
  };
  for(int j=0;j<lc;j++)add(lval[j],false);
  for(int j=0;j<sc;j++)add(sval[j],true);
 }
 int old=g.times[n].ret-g.times[warm].ret;
 int deltas[16]{};
 vector<Time> t(n+1);
 for(int k=0;k<16;k++){
  for(int i=1;i<=n;i++){
   auto&lat=g.recs[i].lat;auto prior=lat;
   if(choices[i]&(1u<<k))lat=4;
   t[i]=g.step(i,t);lat=prior;
  }
  deltas[k]=old-(t[n].ret-t[warm].ret);
  assert(deltas[k]>=0);
 }
 for(int k=0;k<16;k++){
    cout<<argv[2]<<','<<intel<<','<<k;
    for(int j=0;j<3;j++)cout<<','<<counters[j][k];
    cout<<','<<old<<','<<deltas[k]<<'\n';
 }
}
