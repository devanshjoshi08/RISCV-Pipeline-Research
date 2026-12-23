// Reuse only the upstream graph, cache and byte-edge input construction.
// Quantify capacity with an independent sequence of retire, drain and move events.
#define main unused_frontier_main
#include "../frontier/writes/pressure.cc"
#undef main
namespace audit {
using Key=std::pair<int,int>;
struct Part {
 int begin=0,end=0,copy_free=0;
 unsigned long long mask=0;
};
struct Inventory {
 std::set<Key> occupied;
 std::set<Key> moves;
 std::vector<int> drain,exp;
 std::vector<Part> piece;
 const vector<Store>&store;
 int width,rows,depth,latency,retry,warm;
 long requests=0,merges=0,advanced=0,exhausted=0,during=0,first_during=0,threeplus=0;
 long busy=0,oversized=0,allrows=0,unaligned=0,cross=0,oddwidth=0,port_dead=0;
 int maxlive=0,last_event=-1,last_move=-1;
 Inventory(const std::vector<Store>&s,int capacity,int payload,int d,int w):
   drain(s.size()),exp(d?s.size():0),piece(d?s.size():0),store(s),width(payload),rows(capacity),depth(d),latency(2),retry(4),warm(w){}
 int required(int q)const{return width?(store[q].bytes+width-1)/width:1;}
 static unsigned long long bits(const Store&s){
   const unsigned w=s.bytes,p=s.addr%32;
   if(!w||w>32||(w&(w-1))||p%w)return 0;
   return ((1ULL<<w)-1)<<p;
 }
 bool measured(int q)const{return store[q].i>warm;}
 void fire(){
   const auto [cycle,q]=*moves.begin();moves.erase(moves.begin());
   assert(cycle>=last_event);last_event=cycle;
   int left=q-1,right=q;
   auto &a=piece[left];auto &b=piece[right];
   assert(a.end==left&&b.begin==right);
   const int lo=a.begin,hi=b.end;
   if(hi-lo+1>depth||cycle>=drain[lo])return;
   unsigned long long coverage=0;
   for(int k=lo;k<=hi;k++){
     assert(piece[k].mask!=0 && (store[k].addr>>5)==(store[q].addr>>5));
     if(coverage&piece[k].mask)return;
     coverage|=piece[k].mask;
   }
   if(a.copy_free>cycle||b.copy_free>cycle||last_move==cycle){
      if(measured(q))busy++;
      if(cycle<exp[q]){auto result=moves.emplace(cycle+1,q);assert(result.second);}
      else if(measured(q))exhausted++;
      return;
   }
   int finish=cycle+latency;
   last_move=cycle;
   if(measured(q)){
     merges++;threeplus+=hi-lo>=2;
     during+=drain[lo]<=finish;
     first_during+=drain[left]<=finish;
     port_dead+=drain[hi]<=finish;
   }
   // An unexpired segment always owns its youngest logical store's original row.
   assert(required(left)==1&&required(hi)==1);
   auto src=occupied.find({drain[left],left*16});
   auto dst=occupied.find({drain[hi],hi*16});
   assert(src!=occupied.end()&&dst!=occupied.end());
   if(finish<drain[left]){
      occupied.erase(src);
      auto inserted=occupied.emplace(finish,left*16);assert(inserted.second);
      if(measured(q))advanced++;
   }
   for(int k=lo;k<=hi;k++)piece[k]={lo,hi,finish,piece[k].mask};
 }
 int reserve(int q,int now){
   int load=required(q);
   if(q>96)now=std::max(now,drain[q-96]+1);
   for(;;){
     while(!moves.empty()&&moves.begin()->first<=now)fire();
     while(!occupied.empty()&&occupied.begin()->first<now)occupied.erase(occupied.begin());
     if(int(occupied.size())+load<=rows)break;
     int wait=occupied.begin()->first+1;
     if(!moves.empty())wait=std::min(wait,moves.begin()->first);
     assert(wait>now);now=wait;
   }
   return now;
 }
 void allocate(int q,int release,int prior_ready,int ready,bool simple){
   assert(release>=drain[q-1]);
   drain[q]=release;
   auto&v=store[q];
   int count=required(q);
   assert(count>=1&&count<=8);
   for(int p=0;p<count;p++){
      auto inserted=occupied.emplace(release,q*16+p);assert(inserted.second);
   }
   assert(occupied.size()<=unsigned(rows));
   if(measured(q)){
       maxlive=max(maxlive,int(occupied.size()));
       oversized+=count>1;allrows+=count;
       oddwidth+=(v.bytes&(v.bytes-1))!=0;
       unaligned+=bool(v.addr%v.bytes);cross+=(v.addr%32+v.bytes)>32;
   }
   if(!depth)return;
   piece[q]={q,q,0,bits(v)};
   if(q<=1||!simple||!piece[q].mask||!piece[q-1].mask||
      (store[q-1].addr>>5)!=(v.addr>>5)||(piece[q-1].mask&piece[q].mask))return;
   int when=std::max(prior_ready,ready);
   assert(when>last_event);
   exp[q]=when+retry;
   bool unique=moves.emplace(when,q).second;assert(unique);
   if(measured(q))requests++;
 }
};
struct Replay {
 const Panel &p;
 std::vector<Time> clock;
 std::vector<int> ownership;
 Replay(const Panel &input):p(input),clock(p.n+1),ownership(p.stores.size()){}
 void run(const std::string&name,const std::string&mode,int rows,int native,int pieces,int slots){
   Inventory inv(p.stores,rows,native,pieces,p.warm);
   std::vector<int> claims(slots);
   int prior=0,prior2=0;
   long blocked=0,delay=0,split_stalls=0;
   for(int i=1;i<=p.n;++i){
      const auto &rec=p.g.recs[i];const auto &m=p.info[i];
      int q=m.store;
      int rename=clock[i-1].ren;
      if(i>6)rename=max(rename,clock[i-6].ren+1);
      if(i>384)rename=max(rename,clock[i-384].ret+1);
      if(p.g.recs[i-1].miss)rename=max(rename,clock[i-1].done+10);
      if(q){
         int next=inv.reserve(q,rename);
         if(i>p.warm&&next>rename){blocked++;delay+=next-rename;}
         rename=next;
      }
      int start=rename+2;
      for(int k=0;k<rec.parents;k++)start=max(start,clock[rec.producer[k]].done);
      int done=start+rec.lat;
      if(rec.lat>=4){
         for(int k=m.start;k<m.end;k++)done=max(done,clock[p.edges[k]].done+1);
         if(rec.fill&&!m.skip){
             int producer=rec.fill;
             done=max(done,rec.fillDelay?ownership[p.info[producer].store]:clock[producer].done);
         }
      }
      int retire=max(done,clock[i-1].ret);
      if(i>6)retire=max(retire,clock[i-6].ret+1);
      clock[i]={rename,done,retire};
      if(!q)continue;
      const Store&x=p.stores[q];
      int access=x.fromStore?ownership[p.info[x.source].store]:clock[x.source].done;
      if(x.lat>4){
          int issue=done-(rec.lat==1);
          if(slots){
            auto port=std::min_element(claims.begin(),claims.end());
            issue=max(issue,*port);
            access=max(access,issue+x.lat);*port=access;
          }else access=max(access,issue+x.lat);
      }
      ownership[q]=access;
      int sectors=inv.required(q),begin=max(access,retire);
      for(int k=0;k<sectors;k++){
         int step=max(begin,max(prior,prior2+1));
         if(k&&i>p.warm)split_stalls+=step-prior;
         prior2=prior;prior=step;
      }
      int prev=p.stores[q-1].i;
      inv.allocate(q,prior,clock[prev].done,done,p.g.recs[prev].lat==1&&rec.lat==1);
   }
   while(!inv.moves.empty())inv.fire();
   cout<<name<<','<<mode<<','<<slots<<','<<rows<<','<<native<<','<<p.count<<','<<clock[p.n].ret-clock[p.warm].ret<<','<<blocked<<','<<delay;
   for(auto x:{inv.requests,inv.merges,inv.advanced,inv.exhausted,inv.busy,inv.during,inv.first_during,inv.port_dead,inv.threeplus,inv.allrows,inv.oversized,inv.unaligned,inv.cross,inv.oddwidth,split_stalls,long(inv.maxlive)})cout<<','<<x;
   cout<<'\n';
 }
};
}
int main(int argc,char**argv){
  assert(argc==3);
  setenv("SP_ENGINE","1",1);setenv("WA_CACHE","2",1);
  Graph g(1800000,384,6,10,2);g.read(argv[1],true,false);
  Panel p(g,600000);p.ingest(argv[1]);
  audit::Replay sim(p);
  for(int slots:{0,16}){
      sim.run(argv[2],"raw",64,0,0,slots);
      sim.run(argv[2],"prototype",64,0,4,slots);
      sim.run(argv[2],"raw32",64,32,0,slots);
      sim.run(argv[2],"packed32",64,32,4,slots);
      sim.run(argv[2],"plain96",96,16,0,slots);
      sim.run(argv[2],"plain105",105,16,0,slots);
  }
}
