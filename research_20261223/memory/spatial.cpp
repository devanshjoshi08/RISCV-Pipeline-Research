// Causal training on evicted spatial footprints. Frozen miss / redirect labels.
// Tests if redirect-aware ordering changes performance at the same launch count.
#include "../frontier/cut/model.hh"
using namespace cut;
static constexpr int FREQ=0,COST=1,LEAD=2,CROSS=3,GATE=4,STALL=5,LAST=6,NUM=7,NONEPOL=7,IDEAL=8;
const char* names[]={"freq","cost","lead","cross","gate","stall","last","none","full"};
struct Spatial {
 struct Scores {int v[NUM]{};};
 struct Profile{Scores z[64]{};};
 struct Page{
    U addr=0,pc=0,seen=0;
    int off=0,first=0,last=0;
    U selected[NUM]{};
    Scores received[64]{};
 };
 struct Miss {
    int i,lat,gate,trigger=0;
    int policies=0;
 };
 Graph& g;int n,warm,ways,degree;
 int base,measured,pred=0,triggers=0,opportunities=0;
 vector<Miss> misses;
 vector<int> issue;
 vector<Page> active;
 deque<Page> waiting;
 unordered_map<U,Profile> exact,pc;
 Spatial(Graph& g,int warm,int ways,int degree):g(g),n(g.n),warm(warm),ways(ways),degree(degree),
   base(g.times[n].ret),measured(base-g.times[warm].ret),issue(n+1){active.reserve(ways);}
 static U key(U pc,int off){return scramble(pc)^U(off);}
 void learn(Page& e){
   auto& a=exact[key(e.pc,e.off)];auto& b=pc[e.pc];
   for(int j=0;j<64;j++)for(int p=0;p<NUM;p++){
       int val=e.received[j].v[p];
       int& u=a.z[j].v[p];int& v=b.z[(j+64-e.off)&63].v[p];
       if(p==LAST){u=v=val;}
       else{u+=val;v+=val;}
   }
 }
 void choose(Page& e){
   auto& a=exact[key(e.pc,e.off)];auto& b=pc[e.pc];
   for(int p=0;p<NUM;p++){
       pair<long long,int> q[64];int count=0;
       for(int j=0;j<64;j++){
          if(j==e.off)continue;
          auto& s=a.z[j];auto& t=b.z[(j+64-e.off)&63];
          if(!(s.v[FREQ]||t.v[FREQ]))continue;
          // Context-specific correlations first, relative PC history breaks ties.
          long long score=(static_cast<long long>(s.v[p])<<30)+t.v[p];
          q[count++]={score,j};
       }
       int take=min(count,degree);
       partial_sort(q,q+take,q+count,greater<>());
       for(int j=0;j<take;j++)e.selected[p]|=U(1)<<q[j].second;
       if(p)assert(popcount(e.selected[0])==take);
       else if(e.first>warm)pred+=take;
   }
 }
 void observe(int i,U address,int gate){
    auto& r=g.recs[i];assert(r.lat>4);
    while(!waiting.empty()&&waiting.front().last<=i-384){learn(waiting.front());waiting.pop_front();}
    U page=address>>12;int off=(address>>6)&63;
    Page* slot=nullptr;
    for(auto& e:active)if(e.addr==page){slot=&e;break;}
    Miss m{i,r.lat,gate};
    if(!slot){
        if(int(active.size())<ways){active.emplace_back();slot=&active.back();}
        else{
           slot=&*min_element(active.begin(),active.end(),[](const Page&a,const Page&b){return a.last<b.last;});
           slot->last=i;waiting.push_back(*slot);*slot={};
        }
        slot->pc=r.pc;slot->addr=page;slot->off=off;slot->first=i;
        choose(*slot);triggers+=i>warm;
    }else if(!(slot->seen&(U(1)<<off))){
        int trigger=slot->first,time=issue[trigger]+4;
        int open=g.times[gate].ren;
        int gain=max(0,min(int(r.lat)-4,issue[i]-time));
        int gatewait=max(issue[i]+4,open+int(r.lat));
        int gatedgain=max(0,gatewait-max(issue[i]+4,time+int(r.lat)));
        int floor=max(g.times[i-1].ret,i>g.width?g.times[i-g.width].ret+1:0);
        auto& z=slot->received[off];
        z.v[FREQ]=z.v[LAST]=1;
        z.v[COST]=r.lat-4;z.v[LEAD]=gain;z.v[CROSS]=gate>trigger;
        z.v[GATE]=gatedgain;z.v[STALL]=max(g.times[i].done-floor,0);
        if(trigger>warm){
            m.trigger=trigger;opportunities++;
            for(int p=0;p<NUM;p++)if((slot->selected[p]>>off)&1)m.policies|=1<<p;
        }
    }
    slot->last=i;slot->seen|=U(1)<<off;
    if(i>warm){misses.push_back(m);r.lat=4;}
 }
 void inspect(string path){
    bool isarm=path.ends_with(".gz");
    unique_ptr<Source> arm;unique_ptr<v2::Stream> intel;
    if(isarm)arm=make_unique<Source>(path.c_str());else intel=make_unique<v2::Stream>(path.c_str());
    int gate=0;
    for(int i=1;i<=n;i++){
       auto&r=g.recs[i];
       if(g.recs[i-1].miss)gate=i;
       issue[i]=g.times[i].ren+2;
       for(int j=0;j<r.parents;j++)issue[i]=max(issue[i],g.times[r.producer[j]].done);
       U ea=0;
       if(arm){Rec a;if(!arm->read(a))throw runtime_error("short cbp");assert(a.pc==r.pc);if(a.kind==1)ea=a.ea;}
       else{auto a=intel->next();assert(a.pc()==r.pc);ea=a.address(0);}
       if(r.lat>4){assert(ea);observe(i,ea,gate);}
    }
 }
 void run(string id,int gated,int policy){
    size_t idx=0;
    int hit=0,beats=0,prior=0;
    for(int i=warm+1;i<=n;i++){
        auto& r=g.recs[i];
        auto t=g.step(i,g.times);
        if(idx<misses.size()&&misses[idx].i==i){
           issue[i]=t.ren+2;for(int j=0;j<r.parents;j++)issue[i]=max(issue[i],g.times[r.producer[j]].done);
           auto& m=misses[idx++];
           int start=issue[i];
           if(gated){
             int gate=m.gate==i?t.ren:g.times[m.gate].ren;
             start=max(gate,g.times[max(0,i-1024)].ren);
           }
           if(m.trigger&&(policy==IDEAL||((m.policies>>policy)&1))){
              hit++;prior+=m.trigger<m.gate;
              int launch=issue[m.trigger]+4;
              beats+=launch<start;start=min(start,launch);
           }
           t.done=max(t.done,start+m.lat);t.ret=max(t.ret,t.done);
        }
        g.times[i]=t;
    }
    assert(idx==misses.size()&&g.times[n].ret<=base);
    if(!gated&&policy==NONEPOL)assert(g.times[n].ret==base);
    int issued=policy==NONEPOL?0:policy==IDEAL?opportunities:pred;
    cout<<id<<","<<n-warm<<","<<ways<<","<<degree<<","<<gated<<","<<names[policy]<<","<<measured<<","<<misses.size()<<","<<triggers<<","<<issued
        <<","<<hit<<","<<prior<<","<<beats<<","<<base-g.times[n].ret<<endl;
 }
};
int main(int argc,char**argv){
  assert(argc==7);
  int n=atoi(argv[3]),warm=atoi(argv[4]),ways=atoi(argv[5]),degree=atoi(argv[6]);
  Graph g(n,384,6,10,2);
  g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  Spatial p(g,warm,ways,degree);p.inspect(argv[1]);
  for(int b:{0,1})for(int k=0;k<=IDEAL;k++)p.run(argv[2],b,k);
}
