// Causal sparse matching diagnostic. Each static PC owns a bit stream. The
// source prefix and every replayed source bit must already be 64 macros old.
// Dictionary capacity is unbounded. Retrieving the next bit uses no future
// outcome of the destination stream. This is not a timing model.
#include "refbp.h"
enum Mode{SAME,CROSS,ANY,GLOBAL};
static const char *mode_name[]={"same","cross","any","global"};
struct Event{int n,rank,id;bool t,miss;};
struct Segment{
 int ref=-1,src=-1,dst=-1;
 int start=0,source_start=0;
 int calls=0,good=0,wins=0,losses=0;
 int inv=0;
};
struct Site{
 u64 pc=0,h=0;
 int published=0;
 vector<int> list;
 Segment ride[3];
};
struct Score{
 long offered=0,ok=0,wins=0,losses=0,longage=0,source_miss=0;
 void add(bool b,bool miss,int dist,bool wrong){
    offered++;ok+=b;wins+=b&&miss;losses+=!b&&!miss;
    longage+=dist>=4096;source_miss+=wrong;
 }
};
struct Row{
 int recent=-1,other=-1;
 void put(int i,const vector<Event>&e){
   if(recent>=0&&e[recent].id!=e[i].id)other=recent;
   recent=i;
 }
 int cross(int id,const vector<Event>&e)const{return recent>=0&&e[recent].id!=id?recent:other;}
};
struct Replay{
 vector<Event> ev; vector<Site> sites;
 unordered_map<u64,int> index;
 int length,delay,first;string name;
 long ntest=0,err=0,ntotal=0;
 bool permissive;
 Replay(int l,int d,int f,string id,bool permissive_):length(l),delay(d),first(f),name(id),permissive(permissive_){
    assert(l>=16&&l<=64);
 }
 void add(const Macro&a,int n,bool miss){
   int &x=index[a.pc];
   if(!x){x=1+sites.size();sites.emplace_back();sites.back().pc=a.pc;}
   int id=x-1;auto&s=sites[id];
   ev.push_back({n,int(s.list.size()),id,a.taken,miss});s.list.push_back(int(ev.size())-1);
   if(n>=first){ntest++;err+=miss;}ntotal++;
 }
 // Score an extension once the minimum prefix plus 'guard' correct bits
 // have been observed. Keep every mismatch, including the terminal one.
 void scan(Mode mode){
   u64 mask=~u64(0)>>(64-length);
   unordered_map<u64,Row> dictionary;
   dictionary.reserve(ev.size()/8);
   vector<u64> sig(ev.size());vector<bool> valid(ev.size());
   for(auto&s:sites){s.h=0;s.published=0;s.ride[0]={};}
   Segment line;
   u64 global=0;
   int commit=0;
   static constexpr int guards[]={0,8,32,128};
   Score scores[4];
   auto close=[&](Segment&r){
      if(r.calls>=16 && (r.wins>=4||r.losses>=4||r.calls>=1024)&&mode!=GLOBAL)
        printf("S,%s,%s,%llx,%llx,%d,%d,%d,%d,%d,%d,%d\n",name.c_str(),mode_name[mode],(unsigned long long)sites[r.src].pc,(unsigned long long)sites[r.dst].pc,r.inv,r.source_start,r.start,r.calls,r.good,r.wins,r.losses);
      r={};
   };
   auto key=[&](u64 h,int id){
     u64 c=(h&1)?(h^mask):h;
     return mode==SAME?(c^scramble(id+57)):c;
   };
   for(int i=0;i<int(ev.size());i++){
     auto e=ev[i];auto&s=sites[e.id];
     while(commit<i && ev[commit].n+delay<=e.n){
       auto &prior=ev[commit];
       if(valid[commit])dictionary[key(sig[commit],prior.id)].put(commit,ev);
       sites[prior.id].published++;
       commit++;
     }
     u64 h=mode==GLOBAL?global:s.h;
     int rank=mode==GLOBAL?i:e.rank;
     sig[i]=h;
     auto &r=mode==GLOBAL?line:s.ride[0];
     if(rank>=length){
       int ones=popcount(h),dif=popcount((h^(h>>1))&(mask>>1));
       bool use=permissive||((ones>=length/8&&ones<=length-length/8)&&(dif>=length/6&&dif<=length-length/6));
       if(!permissive&&use)for(int j=1;j<=8;j++)if(!((h^(h>>j))&(mask>>j)))use=false;
       valid[i]=use;
       int source=-1;
       if(r.src!=-1){
         int p=r.ref+r.calls;
         if(mode==GLOBAL){if(p<commit)source=p;}
         else {auto&old=sites[r.src];if(p<old.published)source=old.list[p];}
         if(source==-1)close(r);
       }
       if(source<0&&use){
         auto it=dictionary.find(key(h,e.id));
         if(it!=dictionary.end()){
           auto&v=it->second;
           source=mode==CROSS?v.cross(e.id,ev):v.recent;
           if(source>=0){
            auto o=ev[source];
            u64 diffs=h^sig[source];
            // Verify full tags, including static source when grouped by PC.
            if((mode==SAME&&o.id!=e.id)||(diffs&&diffs!=mask))source=-1;
            else{
              r.ref=mode==GLOBAL?source:o.rank;
              r.src=o.id;r.dst=e.id;r.start=e.n;r.source_start=o.n;r.inv=diffs!=0;
            }
           }
         }
       }
       if(source>=0){
        auto o=ev[source];
        assert(o.n+delay<=e.n&&source<i);
        assert((h^sig[source])==(r.inv?mask:0));
        assert(mode!=CROSS||o.id!=e.id);
        bool p=o.t^r.inv;
        bool b=p==e.t;
        if(e.n>=first){
          for(int j=0;j<4;j++)if(r.calls>=guards[j])scores[j].add(b,e.miss,e.n-o.n,o.miss);
          r.wins+=b&&e.miss;r.losses+=!b&&!e.miss;
        }
        r.calls++;r.good+=b;
        if(!b)close(r);
       }
     }
     global=(global*2+e.t)&mask;s.h=(s.h*2+e.t)&mask;
   }
   if(mode!=GLOBAL)for(auto&s:sites)if(s.ride[0].src!=-1)close(s.ride[0]);
   for(int j=0;j<4;j++){
    auto s=scores[j];
    printf("A,%s,%s,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name.c_str(),mode_name[mode],guards[j],ntotal,ntest,err,s.offered,s.ok,s.wins,s.losses,s.longage,s.source_miss);
   }
 }
};
int main(int argc,char**argv){
 assert(argc==9);
 int width=atoi(argv[2]),count=atoi(argv[3]),delay=atoi(argv[4]),length=atoi(argv[5]),shift=atoi(argv[6]);
 Input in(argv[1],width,count);
 Reference bp(delay,true,shift);
 Replay r(length,delay,count/3,argv[8],atoi(argv[7]));
 for(int i=0;i<count;i++){
   auto a=in.next();if(a.type==NONE)continue;
   auto p=bp.at(a,i);
   if(a.type==COND)r.add(a,i,p.pred!=a.taken);
 }
 if(!width)assert(in.pos==in.bytes.size());
 vector<u8>().swap(in.bytes);
 for(auto mode:{SAME,CROSS,ANY,GLOBAL})r.scan(mode);
}
