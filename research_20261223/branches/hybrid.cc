// C2 controls. One full sparse next-bit predictor, one 2K entry variant
// alongside the 256-entry, either-PC local replay filter. All choices at
// the current event are independent of its label and base decision.
#define PAG_MODEL_ONLY
#include "pag.cc"
struct Method{
 const char *label; Mode mode;int capacity,sampling,table;
};
constexpr Method cases[]={
 {"P4",ANY,0,0,4},{"P2",ANY,0,0,2},
 {"either",ANY,512,0,0},
 {"half",ANY,256,0,0},
 {"mix",ANY,256,0,2},
 {"content16",ANY,256,16,2},
 {"content32",ANY,256,32,2},
 {"content64",ANY,256,64,2},
 {"content128",ANY,256,128,2},
 {"same32",SAME,256,32,2},
 {"cross32",CROSS,256,32,2},
};
struct Model{
 Method config;
 Tiles tile;
 long error=0,offer=0,wins=0,losses=0,twins=0,tlosses=0,conflicts=0,overlap=0;
 int ans=-1,q=-1,pag=-1;
 Model(Method m,int delay,int start):config(m),tile(max(1,m.capacity),m.mode,32,delay,2,start){tile.sampling=m.sampling;}
 void issue(int n,u64 pc,int p2,int p4){
   pag=config.table==2?p2:config.table==4?p4:-1;
   q=config.capacity?tile.predict(pc,n):-1;
   ans=q>=0?q:pag;
 }
 void feedback(const Control&e,bool base){
   if(config.capacity)tile.feedback(e,base,q);
   if(e.n<tile.start)return;
   bool miss=base!=e.taken;
   error+=miss;
   if(ans<0)return;
   bool good=ans==e.taken;
   offer++;wins+=good&&miss;losses+=!good&&!miss;
   twins+=good&&miss&&q>=0;tlosses+=!good&&!miss&&q>=0;
   conflicts+=q>=0&&pag>=0&&q!=pag;
   overlap+=q>=0&&pag>=0&&good&&miss;
 }
};
int main(int argc,char**argv){
 assert(argc==8);
 int width=atoi(argv[2]),count=atoi(argv[3]),start=atoi(argv[4]);
 int delay=atoi(argv[5]);string closed=argv[6];auto name=argv[7];
 BranchInput in(argv[1],width,count);if(start<0)start=in.count/3;
 Reference bp(delay);
 vector<Model> models;
 for(auto &m:cases)if(closed=="all"||closed==m.label)models.emplace_back(m,delay,start);
 if(closed=="P8")models.emplace_back(Method{"P8",ANY,0,0,4},delay,start);
 assert(!models.empty());
 PAg p2(32,0,2048),p4(32,0,closed=="P8"?8192:4096);p2.banks[0].tagbits=16;
 if(closed=="P8")p4.banks[0].tagbits=15;
 long branches=0;
 for(auto&e:in.ctrl){
   if(e.type!=COND){bp.at(e.unfold(),e.n);continue;}
   // Split PAg observation for closed-loop feedback. at() uses its final
   // two fields only to enqueue the current label after a completed lookup.
   int a=p2.at(e,false,-1,delay,start),b=p4.at(e,false,-1,delay,start);
   for(auto&m:models)m.issue(e.n,e.pc,a,b);
   bool base=bp.at(e.unfold(),e.n,closed=="all"?-1:models.front().ans).pred;
   p2.pending.back().miss=p4.pending.back().miss=(base!=e.taken);
   for(auto&m:models)m.feedback(e,base);
   branches+=e.n>=start;
 }
 for(auto&m:models){
    auto&s=m.tile.stat;
    auto&p=m.config.table==2?p2:p4;
    printf("%s,%s,%d,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,
     m.config.label,closed!="all",in.count,start,branches,m.error,m.offer,m.wins,m.losses,
     m.twins,m.tlosses,m.overlap,m.conflicts,s.accesses,s.writes,
     m.config.table?p.reads:0L,m.config.table?p.writes:0L);
 }
}
