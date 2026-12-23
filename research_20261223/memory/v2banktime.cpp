// Correct-path timing sensitivity, using a predecoded true-dependence graph.
// Fixed per-macro cache outcomes by program order. No cache coherence, prefetch,
// wrong path, MSHR or replay of consumers. Store data gates store execution.
#include "bank.h"
#include <queue>
#include <sstream>
#include <map>
struct Program {
  struct Edge{int child,next;};
  struct Node{
    u64 ea=0;
    int list[2]{-1,-1};
    int parent=0;
    bool store=false,miss=false;
    u8 load=0,latency=1;
  };
  struct Store{u64 ea;int n,w;};
  vector<Node> nodes;
  vector<Edge> edges;
  AccessCache l1{48,12},l2{1024,8};
  int regs[256]{},sn=0;
  Store sq[114]{};
  u64 gh=0;u8 gshare[65536]{};
  Program(int n):nodes(n+1){edges.reserve(2*n);}
  void connect(int p,int child){
    if(!p)return;
    auto& head=nodes[p>>1].list[p&1];
    edges.push_back({child,head});head=edges.size()-1;
    nodes[child].parent++;
  }
  void add(int n,bool arm,u64 pc,u64 ea,int lw,u64 dst,int sw,int ni,const u8* src,int no,const u8* out,
           int update,bool cond,bool taken,bool slow){
    auto& a=nodes[n];a.ea=ea;a.store=sw>0;a.load=lw;a.latency=slow?3:1;
    if(cond){
       auto& c=gshare[((pc>>1)^gh)&65535];
       a.miss=(c>=2)!=taken;c=taken?min(c+1,3):max(c-1,0);gh=gh*2+taken;
    }
    for(int j=0;j<ni;j++){
       int r=src[j];if(!arm&&(!r||r==26||(r==6&&(lw||sw))))continue;
       connect(regs[r],n);
    }
    if(lw){
      bool hot=l1.hit(ea>>6,n),warm=l2.hit(ea>>6,n);
      a.latency=(hot?4:warm?14:160)+(sw!=0);
      u64 needed=lw==64?~0ULL:(1ULL<<lw)-1;
      for(int j=1;j<=min(sn,114)&&needed;j++){
         auto& s=sq[(sn-j)%114];
         if(n-s.n>512)break;
         if(s.ea>=ea+lw||s.ea+s.w<=ea)continue;
         int lo=max(s.ea,ea)-ea,hi=min(s.ea+s.w,ea+lw)-ea;
         u64 cover=(~0ULL<<lo)&(hi==64?~0ULL:(1ULL<<hi)-1);
         if(!(needed&cover))continue;
         connect(2*s.n,n);needed&=~cover;
      }
    }
    if(sw){
      if(!lw){l1.hit(dst>>6,n);l2.hit(dst>>6,n);a.latency=1;}
      sq[sn++%114]={dst,n,sw};
    }
    for(int j=0;j<no;j++){
       int r=out[j];if(arm?r==65:(!r||r==26))continue;
       regs[r]=2*n+(r==update);
    }
  }
  void ingest(const string& file){
    int end=nodes.size()-1;
    if(file.ends_with(".gz")){
       Reader reader(file);Inst a;
       for(int n=1;n<=end;n++){
          require(reader.next(a)&&a.size<=64,"bad arm");
          add(n,true,a.pc,a.ea,a.load()?a.size:0,a.ea,a.store()?a.size:0,a.nin,a.src,a.nout,a.dst,
              a.upd?a.base:-1,a.type==3,a.taken,a.type==6||a.type==7);
       }
    }else{
       V2Reader r(file);
       int got=r.scan(end,[&](int n,const V2&a){
          require(!a.ld[1]&&!a.sto[1]&&a.features==3&&a.lsize[0]<=64&&a.ssize[0]<=64,"bad v2");
          add(n,false,a.pc,a.ld[0],a.ld[0]?a.lsize[0]:0,a.sto[0],a.sto[0]?a.ssize[0]:0,4,a.src,2,a.dst,
              -1,a.br&&a.branch_type==2,a.taken,a.type!=0);
       });
       require(got==end,"short v2");
    }
  }
};
struct Timing {
   const Program& p;
   struct Live {int done=0;u8 needed=0,progress=0;bool eager=false;};
   vector<Live> a;
   vector<int> events[256];
   priority_queue<int,vector<int>,greater<int>> loads,stores;
   int skip,when=0,retired=0,begin=0,last=0,lq=0,sq=0,branch_stop=0;
   int look,retry,migrate,ports,share;
   int probes=0,denied=0,retries=0,collisions=0,moves=0,blocks=0,traffic=0,ld=0,split=0,stall=0,train=0;
   bool ideal=false,perfect_branch=false;
   BankMap map;
   Timing(const Program& p,int skip,int look,int retry,int move,int ports,int share,int mode,int t,int seed):
     p(p),a(p.nodes.size()),skip(skip),look(look),retry(retry),migrate(move),ports(ports),share(share),map(mode,t,seed){
       for(size_t i=1;i<a.size();i++){
          require(p.nodes[i].parent<255,"edge count");
          a[i].needed=p.nodes[i].parent+1;
       }
       require(ports<=3&&look>=ports&&look<=12&&move>0&&retry>0&&retry<256,"params");
   }
   void post(int n,int type,int delay){events[(when+delay)&255].push_back(4*n+type);}
   void finish(int n){
      auto& x=p.nodes[n];
      if(x.list[1]>=0&&!a[n].eager){post(n,2,1);a[n].eager=true;}
      post(n,1,x.latency);
   }
   void wake(int n){
      require(a[n].needed>0,"double signal");if(--a[n].needed)return;
      auto& x=p.nodes[n];
      if(x.load)loads.push(n);else if(x.store)stores.push(n);else finish(n);
   }
   void service(){
      auto& ev=events[when&255];
      for(int u:ev){
         int n=u>>2,kind=u&3;
         if(kind==0)wake(n);
         else if(kind==3)loads.push(n);
         else{
            auto& x=p.nodes[n];
            for(int e=x.list[kind-1];e>=0;e=p.edges[e].next)wake(p.edges[e].child);
            if(kind==1){
               a[n].done=when+1;
               if(x.miss&&!perfect_branch)branch_stop=when+10;
            }
         }
      }
      ev.clear();
      for(int j=0;j<2&&!stores.empty();j++){finish(stores.top());stores.pop();}
   }
   void frontend(){
      int end=p.nodes.size()-1;
      for(int j=0;j<8&&retired<last;j++){
         int i=retired+1;
         if(!a[i].done||a[i].done>when)break;
         retired=i;
         if(p.nodes[i].load)lq--;
         if(p.nodes[i].store)sq--;
         if(i==skip)begin=when;
      }
      if(when<branch_stop)return;
      for(int j=0;j<6&&last<end&&last<retired+512;j++){
         auto& x=p.nodes[last+1];
         if((x.load&&lq==192)||(x.store&&sq==114))break;
         last++;
         lq+=x.load!=0;sq+=x.store;
         post(last,0,2);
         if(x.miss&&!perfect_branch){branch_stop=1<<30;break;}
      }
   }
   void probe(){
      if(loads.empty())return;
      int used=0,seen=0,group=0,back[12]{},nback=0;
      RowAddress addresses[3]{};
      u64 owners[8]{};
      int count[8]{};
      bool measured=false;
      int reserved=when<map.blocked?map.moving:0;
      while(!loads.empty()&&seen<look&&used<ports){
         int n=loads.top();loads.pop();seen++;
         bool report=n>skip;
         auto& x=p.nodes[n];auto& l=a[n];
         int left=x.load-l.progress;
         u64 ea=x.ea+l.progress;
         int take=min({left,16,64-int(ea&63)});
         RowAddress row{ea,take};require(row.valid,"split");
         int banks=map.index(row);u64 owner=share?(ea>>6)&63:ea>>6;
         measured|=report;
         if(group<ports)addresses[group++]=row;
         bool held=(banks&reserved)!=0;
         bool collision=false;
         for(int bits=banks;bits;bits&=bits-1){
            int j=__builtin_ctz(bits);collision|=count[j]>=2||(count[j]&&owners[j]!=owner);
         }
         probes+=report;
         if(!ideal&&(held||collision)){
            denied+=report;blocks+=report&&held;collisions+=report&&!held;
            if(look>ports||held){back[nback++]=n;continue;}
            retries+=report;post(n,3,retry);continue;
         }
         used++;
         if(x.list[1]>=0&&!l.eager){post(n,2,1);l.eager=true;}
         for(int bits=banks;bits;bits&=bits-1){
            int j=__builtin_ctz(bits);count[j]++;owners[j]=owner;
         }
         if(!l.progress)ld+=report;else split+=report;
         l.progress+=take;
         if(l.progress==x.load)finish(n);
         else back[nback++]=n;
      }
      for(int j=0;j<nback;j++)loads.push(back[j]);
      if(!reserved&&map.threshold){
         int changes=map.train(addresses,group,when,migrate);
         if(measured&&group>1)train++;
         if(changes&&measured){moves++;traffic+=popcount(unsigned(changes))*8*12*2;}
      }
      if(reserved&&measured)stall++;
   }
   void run(){
      int end=p.nodes.size()-1;
      while(retired<end){
         when++;require(when<100000000,"watchdog");service();frontend();probe();
      }
      require(!lq&&!sq&&loads.empty()&&stores.empty(),"leak");
   }
};
static std::map<string,string> maps(const string& file){
   ifstream f(file);require(bool(f),"missing maps");string line;
   std::map<string,string> result;
   getline(f,line);
   while(getline(f,line)){
      istringstream s(line);string part[9];for(auto& x:part)getline(s,x,',');
      result[part[0]+":"+part[1]+":"+part[5]]=part[8];
   }
   return result;
}
int main(int argc,char**argv)try{
   require(argc>=10,"v2banktime maps.csv ports look retry migration share perfect seed stage:name=file...");
   int ports=stoi(argv[2]),look=stoi(argv[3]),retry=stoi(argv[4]),move=stoi(argv[5]),share=stoi(argv[6]),perfect=stoi(argv[7]),seed=stoi(argv[8]);
   auto layouts=maps(argv[1]);BankMap::init();
   cout<<"stage,trace,ports,look,retry,migration,share,perfect,seed,policy,cycles,loads,probes,split,denied,collisions,held,retries,moves,bytes,stall,train"<<endl;
   for(int i=9;i<argc;i++){
      string arg=argv[i],id=arg.substr(0,arg.find('=')),stage=id.substr(0,id.find(':')),name=id.substr(id.find(':')+1);
      int end=stage=="v2"?2000000:stage=="phase2"?1800000:2400000;
      Program p(end);p.ingest(arg.substr(arg.find('=')+1));
      int check=-1;
      for(string policy:{"ideal","mod","fold","disjoint_linear","warm_linear","warm_skew","adapt","swap"}){
          int m=policy=="swap"?4:0,t=policy=="swap"||policy=="adapt"?24:0;
          Timing z(p,400000,look,retry,move,ports,share,m,t,seed);
          z.ideal=policy=="ideal";z.perfect_branch=perfect;
          if(!z.ideal&&!t){
             const auto& row=layouts.at(id+":"+policy);require(row.size()==64,"bad map");
             for(int k=0;k<64;k++)z.map.table[k].rotation=row[k]-'0';
          }
          z.run();if(check>=0)require(check==z.ld,"load count");check=z.ld;
          cout<<stage<<","<<name<<","<<ports<<","<<look<<","<<retry<<","<<move<<","<<share<<","<<perfect<<","<<seed<<","<<policy
             <<","<<z.when-z.begin<<","<<z.ld<<","<<z.probes<<","<<z.split<<","<<z.denied<<","<<z.collisions<<","<<z.blocks<<","<<z.retries
             <<","<<z.moves<<","<<z.traffic<<","<<z.stall<<","<<z.train<<endl;
      }
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
