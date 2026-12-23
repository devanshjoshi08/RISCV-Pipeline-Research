// B7-R: Does a completed run at one branch reveal a future run length at
// another, after conventional loop and local pattern controls? No data values.
#include "branch_io.h"
#include "refbp.h"
namespace runs{
constexpr int W=16;
// Store direction in bit 0. Reconstruct canonical high-address PCs exactly.
// The runtime asserts bit 63 copies bit 62, including kernel-space addresses.
static inline u64 unpack(u64 id){return (id>>1)|(id&(1ULL<<63));}
enum Variant{LAST,LOCAL,OTHER,CHANGING,ALL,ALL_VAR,SELF_PLUS,BLIND,BLIND_VAR,SELF_BLIND,FULL,FULL_VAR,COUNT};
const char* names[]={"last","local","other","changing","both","both_change","self_plus","adjacent","adjacent_change","self_adjacent","full","full_change"};
struct Source{u64 id=0;int len=0,ended=0;u64 ready=0,issued=0;};
struct Recent{
 array<Source,W> a{};
 void push(Source s){
   if(s.len<2)return;
   int n=0;while(n<W-1&&a[n].id!=s.id)n++;
   for(;n>0;n--)a[n]=a[n-1];
   a[0]=s;
 }
};
struct Pick{int n=0,conf=0;u64 id=0;};
struct Offset{
 int delta=0,good=0,var=0,prev=0;
 void add(int x,int y){
   int d=y-x;
   if(!prev||d!=delta){delta=d;good=1;var=0;}
   else{good=min(63,good+1);var=min(15,var+(x!=prev));}
   prev=x;
 }
 void offer(Pick&p,int x,u64 id,int minchange)const{
   if(good<3||var<minchange||abs(delta)>8||x+delta<1||x+delta>8192)return;
   int c=min(31,good)+(var>=minchange&&var>=2?16:0);
   if(c>p.conf)p={x+delta,c,id};
 }
};
struct Rule{
 array<Offset,3> models{};
 void add(int x,int y){
   for(int j=0;j<3;j++)models[j].add((x<<j)>>1,y);
 }
 void offer(Pick&p,int x,u64 id,int m)const{
   if(x)for(int j:{1,0,2})models[j].offer(p,(x<<j)>>1,id,m);
 }
};
struct Context{array<int,4> own{};Recent src;u64 ghr=0;};
struct Epoch{
 int len=0;bool dir=false;
 Context start;int begin=0;
 array<Pick,COUNT> pick;
 array<int,4> history[2]{};
};
struct Learned{
 array<Rule,4> lag;
 array<Rule,W> blind;
 unordered_map<u64,Offset> compressed;
 Offset trend,acceleration;
 set<int> seen;
 unordered_map<int,Offset> markov,path;
 unordered_map<u64,Rule> cross;
 int8_t chosen[COUNT][6]{};
 template<class F>static void contexts(const Context&c,F visit){
   u64 own=0,global=0;
   for(int j=0;j<4;j++){
     own=scramble(own^(u64(c.own[j])<<4)^j);visit(own);
     global=scramble(global^(u64(c.src.a[j].len)<<6)^(j+8));visit(global);
     visit(global^scramble(c.ghr&0xffff));
   }
 }
 void add(const Context&c,int n,u64 pc,bool extended){
   if(extended){
     seen.insert(n);
     contexts(c,[&](u64 key){compressed[key].add(1,n);});
     if(c.own[0])trend.add(c.own[0],n);
     if(c.own[1])acceleration.add(2*c.own[0]-c.own[1],n);
     for(int j=0;j<W;j++)if(c.src.a[j].len&&(unpack(c.src.a[j].id))!=pc)blind[j].add(c.src.a[j].len,n);
   }
   for(int j=0;j<4;j++)if(c.own[j])lag[j].add(c.own[j],n);
   if(c.own[0])markov[c.own[0]].add(1,n);
   path[c.ghr&0xffff].add(1,n);
   for(auto&s:c.src.a)if(s.id&&unpack(s.id)!=pc)cross[s.id].add(s.len,n);
 }
 void select(Epoch&e,u64 pc,bool extended){
   auto&c=e.start;
   auto&p=e.pick;p.fill({});
   p[LAST]={c.own[0],0,0};
   for(int j=0;j<4;j++)lag[j].offer(p[LOCAL],c.own[j],0,0);
   auto mark=[&](auto&table,int key){
      auto it=table.find(key);
      if(it!=table.end()&&it->second.good>=3&&it->second.good>p[LOCAL].conf){
         p[LOCAL]={it->second.delta+1,it->second.good,0};
      }
   };
   mark(markov,c.own[0]);mark(path,c.ghr&0xffff);
   for(auto&s:c.src.a)if(s.id&&(unpack(s.id))!=pc){
      auto it=cross.find(s.id);
      if(it==cross.end())continue;
      it->second.offer(p[OTHER],s.len,s.id,0);
      it->second.offer(p[CHANGING],s.len,s.id,2);
   }
   p[ALL]=p[OTHER].conf>p[LOCAL].conf?p[OTHER]:p[LOCAL];
   p[ALL_VAR]=p[CHANGING].conf>p[LOCAL].conf?p[CHANGING]:p[LOCAL];
   if(extended){
     auto&choice=p[SELF_PLUS];choice=p[LOCAL];
     auto suggest=[&](int n,int score){if(n>0&&n<=8192&&score>=3&&score>choice.conf)choice={n,score,0};};
     if(c.own[0])suggest(c.own[0]+trend.delta,trend.good);
     if(c.own[1])suggest(2*c.own[0]-c.own[1]+acceleration.delta,acceleration.good);
     contexts(c,[&](u64 key){auto it=compressed.find(key);if(it!=compressed.end())suggest(it->second.delta+1,it->second.good);});
     for(int j=0;j<W;j++){
        auto&s=c.src.a[j];if(!s.len||(unpack(s.id))==pc)continue;
        blind[j].offer(p[BLIND],s.len,s.id,0);
        blind[j].offer(p[BLIND_VAR],s.len,s.id,2);
     }
     p[SELF_BLIND]=p[BLIND].conf>choice.conf?p[BLIND]:choice;
     p[FULL]=p[OTHER].conf>choice.conf?p[OTHER]:choice;
     p[FULL_VAR]=p[CHANGING].conf>choice.conf?p[CHANGING]:choice;
   }
 }
};
struct Train{
 int n;u64 id;int bin;bool miss;
 array<bool,COUNT> disagree{};
 Context c;
 int length=0;u64 released=0;
};
struct Score{
 long off=0,rawg=0,rawb=0,win=0,loss=0,endpoint=0,transfer=0;
};
struct Predictor{
 int delay,start;const char* idtag=nullptr;bool extended=false,timed=false;int source_policy=0;
 unordered_map<u64,Learned> models;
 unordered_map<u64,Epoch> histories;
 deque<Train> queue;
 Recent recent;
 u64 ghr=0;
 long all=0,err=0,flip=0,n2=0,n4=0,n16=0,same=0,hit=0,near=0,unseen=0;
 Score score[COUNT];
 Predictor(int d,int f):delay(d),start(f){}
 void drain(u64 n){
   while(!queue.empty()&&queue.front().released<=n){
      auto&q=queue.front();auto&l=models[q.id];
      if(q.length)l.add(q.c,q.length,unpack(q.id),extended);
      for(int k=0;k<COUNT;k++)if(q.disagree[k]){
        auto&v=l.chosen[k][q.bin];v=clamp(v+(q.miss?1:-1),-8,15);
      }
      queue.pop_front();
   }
 }
 void at(const Control&e,Reference::Guess g,u64 issued=0,u64 ready=0){
   drain(timed?issued:u64(e.n));
   u64 pc=e.pc;assert(unpack(pc<<1)==pc);auto&r=histories[pc];
   bool miss=g.pred!=e.taken;
   bool switched=r.len>0&&r.dir!=e.taken;
   bool test=e.n>=start;
   if(test){
      all++;err+=miss;
      if(miss&&switched){
        flip++;n2+=r.len>=2;n4+=r.len>=4;n16+=r.len>=16;
        bool exact=false,close=false;
        bool repeat=r.start.own[0]==r.len;
        for(auto&s:r.start.src.a)if(s.id&&(unpack(s.id))!=pc){
           exact|=s.len==r.len;close|=abs(s.len-r.len)<=1;
        }
        same+=repeat;hit+=exact;near+=close;unseen+=exact&&!repeat&&r.len>=4;
      }
   }
   if(r.len){
     u64 id=(pc<<1)|r.dir;auto&l=models[id];
     int bin=g.confidence*2+(g.pred!=r.dir);
     Train q{e.n,id,bin,miss,{},{}};
     q.released=timed?ready:u64(e.n+delay);
     bool useful=false;
     for(int k=0;k<COUNT;k++){
       int len=r.pick[k].n;
       if(!len||r.len>len)continue;
       if(r.pick[k].id&&source_policy){
         bool live=false;
         for(auto&s:r.start.src.a)if(s.id==r.pick[k].id)live=(source_policy==1?s.issued+2:s.ready)<=issued;
         if(!live)continue;
       }
       bool pred=r.dir^(r.len==len);bool change=pred!=g.pred;
       q.disagree[k]=change;useful|=change;
       if(!test)continue;
       auto&t=score[k];t.off++;
       if(change){
         t.rawg+=miss;t.rawb+=!miss;
         if(l.chosen[k][bin]>=3){
           t.win+=miss;t.loss+=!miss;t.endpoint+=miss&&switched;t.transfer+=miss&&r.pick[k].id!=0;
           if(idtag){
             Source src{};
             if(r.pick[k].id)for(auto&s:r.start.src.a)if(s.id==r.pick[k].id)src=s;
             printf("S,%s,%s,%llx,%d,%d,%d,%d,%d,%d,%d,%llx,%d,%d,%d,%d\n",idtag,names[k],(unsigned long long)pc,e.n,g.pred,e.taken,miss,r.begin,r.len,len,(unsigned long long)(unpack(src.id)),int(src.id&1),src.len,src.ended,r.pick[k].conf);
             if(extended)printf("T,%llu,%llu,%llu,%llu,%d\n",(unsigned long long)src.issued,(unsigned long long)src.ready,(unsigned long long)issued,(unsigned long long)ready,!l.seen.count(len));
           }
         }
       }
     }
     if(switched){
       q.c=r.start;q.length=r.len;
       auto&h=r.history[r.dir];for(int j=3;j>0;j--)h[j]=h[j-1];h[0]=r.len;
       recent.push({id,r.len,e.n,ready,issued});
     }
     if(useful||switched)queue.push_back(q);
   }
   ghr=ghr*2+e.taken;
   if(!r.len||switched){
     r.dir=e.taken;r.len=1;r.begin=e.n;
     r.start={r.history[r.dir],recent,ghr};
     models[(pc<<1)|r.dir].select(r,pc,extended);
   }else r.len++;
 }
 void report(const char*name){
   for(int k=0;k<(extended?COUNT:ALL_VAR+1);k++){
     auto s=score[k];
     printf("%s,%s,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",
       name,names[k],all,err,flip,n2,n4,n16,same,hit,near,unseen,s.off,s.rawg,s.rawb,s.win,s.loss,s.endpoint,s.transfer);
   }
 }
};
}
#ifndef RHYTHM_LIB
int main(int argc,char**argv){
 assert(argc==7);
 int width=atoi(argv[2]),count=atoi(argv[3]),first=atoi(argv[4]),delay=atoi(argv[5]);
 BranchInput in(argv[1],width,count);if(first<0)first=in.count/3;
 Reference bp(delay);
 runs::Predictor r(delay,first);
 for(auto&e:in.ctrl){
    auto g=bp.at(e.unfold(),e.n);
    if(e.type==COND)r.at(e,g);
 }
 r.report(argv[6]);
}
#endif
