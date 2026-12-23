// Earliest availability of candidate pointer-like information before a demand miss.
// An address or value is only a witness. No claim of causation or a realizable trigger.
#include "../frontier/cut/model.hh"
using namespace cut;
struct Seen {
  int first[5]{},last[5]{};
  void add(int kind,int n){if(!first[kind])first[kind]=n;last[kind]=n;}
};
struct Arrival {
  struct Miss {int i,lat,gate;Seen at[2];};
  Graph& g;int n,warm,base;
  vector<int> issue;
  vector<Miss> misses;
  vector<int> events;
  Arrival(Graph& g,int warm):g(g),n(g.n),warm(warm),base(g.times[g.n].ret),issue(n+1){}
  void ingest(string file){
     unordered_map<U,Seen> maps[2];
     auto offer=[&](U a,int kind,int n){
        if(!a)return;
        if(kind>=2&&(a<65536||((a>>48)!=0&&(a>>48)!=65535)))return;
        maps[0][a>>6].add(kind,n);maps[1][a>>12].add(kind,n);
     };
     auto visit=[&](int i,U ld,U st,int gate){
        auto& r=g.recs[i];
        if(i>warm&&r.lat>4){
           assert(ld);
           misses.push_back({i,r.lat,gate,{maps[0][ld>>6],maps[1][ld>>12]}});
           r.lat=4;
        }
        if(ld||st){
           auto& x=issue[i];x=g.times[i].ren+2;for(int j=0;j<r.parents;j++)x=max(x,g.times[r.producer[j]].done);
           if(i>warm)events.push_back(i);
        }
        offer(ld,0,i);offer(st,1,i);
     };
     int gate=0;
     if(file.ends_with(".gz")){
        Source f(file.c_str());Rec r;
        U regs[66]{};
        for(int i=1;i<=n;i++){
           if(!f.read(r))throw runtime_error("short CBP");
           assert(r.pc==g.recs[i].pc);
           if(g.recs[i-1].miss)gate=i;
           visit(i,r.kind==1?r.ea:0,r.kind==2?r.ea:0,gate);
           if(r.kind==2&&r.size==8&&r.nin==2+r.offset&&r.in[r.nin-1]<31)offer(regs[r.in[r.nin-1]],3,i);
           int base=-1;
           if(r.upd)for(int k=0;k<r.nout;k++)if(r.out[k]<32&&find(r.in,r.in+r.nin,r.out[k])!=r.in+r.nin)base=r.out[k];
           for(int j=0;j<r.nout;j++){
              int d=r.out[j];regs[d]=r.v[j].lo;
              if(d>=31)continue;
              if(r.kind==1&&d!=base&&r.size>=8)offer(r.v[j].lo,2,i);
              else if(r.alu()||d==base)offer(r.v[j].lo,4,i);
           }
        }
     }else{
        v2::Stream f(file.c_str());
        for(int i=1;i<=n;i++){
           auto& r=f.next();assert(r.pc()==g.recs[i].pc);
           if(g.recs[i-1].miss)gate=i;
           visit(i,r.address(0),r.address(4),gate);
           for(int j:{0,4})if(r.address(j))for(int q=0;q+8<=r.size(j);q+=8)offer(r.read(128+64*j+q),j==0?2:3,i);
        }
     }
  }
  void run(string id,int grain,int mask,int gated,int recent){
     size_t ev=0,j=0;int prior=0,early=0,deep=0,short_lead=0,old=0,through=0;
     for(int i=warm+1;i<=n;i++){
         auto t=g.step(i,g.times);
         if(ev<events.size()&&events[ev]==i){
            ev++;auto&r=g.recs[i];issue[i]=t.ren+2;
            for(int k=0;k<r.parents;k++)issue[i]=max(issue[i],g.times[r.producer[k]].done);
         }
         if(j<misses.size()&&misses[j].i==i){
            auto& m=misses[j++];int start=issue[i];
            int horizon=g.times[i-1024].ren;
            if(gated)start=max(horizon,m.gate==i?t.ren:g.times[m.gate].ren);
            int oldstart=start,best=0;bool available=false;
            for(int k=0;k<5;k++)if(mask&(1<<k)){
                int src=recent?m.at[grain].last[k]:m.at[grain].first[k];
                if(src&&(!recent||i-src<=1024)){
                   available=true;
                   int launch=max(horizon,(k<2?issue[src]:g.times[src].done)+1);
                   if(launch<start){start=launch;best=src;}
                }
            }
            prior+=available;
            if(start<oldstart){
               early++;deep+=m.lat==170;short_lead+=oldstart-start<8;
               old+=i-best>1024;through+=m.gate>best;
            }
            t.done=max(t.done,start+m.lat);t.ret=max(t.ret,t.done);
         }
         g.times[i]=t;
     }
     assert(j==misses.size()&&ev==events.size()&&g.times[n].ret<=base);
     if(!gated&&!mask)assert(g.times[n].ret==base);
     cout<<id<<","<<grain<<","<<mask<<","<<gated<<","<<recent<<","<<base-g.times[warm].ret<<","<<misses.size()<<","<<prior<<","<<early<<","<<deep
         <<","<<short_lead<<","<<old<<","<<through<<","<<base-g.times[n].ret<<endl;
  }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>1024);
  Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  Arrival a(g,warm);a.ingest(argv[1]);
  for(int grain:{0,1})for(int gated:{0,1}){
     for(int mask:{0,1,3,4,8,7,15,31})a.run(argv[2],grain,mask,gated,0);
     for(int mask:{3,7,15,31})a.run(argv[2],grain,mask,gated,1);
  }
}
