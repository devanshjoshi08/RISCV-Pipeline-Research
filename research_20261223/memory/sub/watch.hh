#pragma once
// Independent timestamp tracking, shared between a staged CPU and cache implementation.
// Single core. One dynamic demand read at most per instruction is checked at injection.
#include <vector>
#include "range.hh"
#include "causal.hh"
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <algorithm>
#include <climits>
namespace watch {
using T=std::uint32_t;using U=std::uint64_t;
constexpr U token=1ULL<<63;
struct Stamp {
   T issue=0,start=0,lookup=0,respond=0,match=0,deliver=0,done=0,use=0,child=0;
   T source=0,own=0,kind=0,origin=0,count=0,ready=0,snap=0,delta=0,receipt=0,channel=0,accept=0,leader=0,exec=0;bool load=false,waited=false;
};
struct Sources {T ids[4]{};int n=0;};
struct Sample {
   T id,issue,start,lookup,respond,match,deliver,done,use,child,source,own,kind,origin,snap,delta,receipt,channel,accept,leader;
};
struct State {
   Causal causal;
   std::vector<Stamp> time=std::vector<Stamp>(1100000);
   std::vector<Sources> edges=std::vector<Sources>(1100000);
   std::vector<Range> widths=ranges();
   T badBranch=0,totalBranch=0;
   const void* bus=nullptr;
   int noMerge=std::getenv("WATCH_NO_RQ")?std::atoi(std::getenv("WATCH_NO_RQ")):0;
   T firstLeader=0;
   T owner[2048]{};
   void wq(const std::vector<U>&ids){
      for(auto id:ids)if(id&token)time.at(T(id)).channel=1;
   }
   int tagged=std::getenv("WATCH_TAG")?std::atoi(std::getenv("WATCH_TAG")):0;
   int limit=std::getenv("WATCH_BW")?std::atoi(std::getenv("WATCH_BW")):0;
   int floor=std::getenv("WATCH_MIN")?std::atoi(std::getenv("WATCH_MIN")):0;
   T hot=0,high=0,busy=0,maxready=0,packets=0,absent=0,peak=0,pairs=0,named=0;
   // Calls are sequenced by the simulator. Same timestamp still has a defined order.
   void set(T i,int what,T now){
      Stamp&q=time.at(i);
      if(what==1){if(!q.start)q.start=now;return;}
      if(what==2){if(!q.lookup)q.lookup=now;return;}
      if(what==6||what==3){if(!q.accept)q.accept=now;if(what==6)return;}
      if(!q.respond){q.respond=now;q.origin=what;}
   }
   void stage(const std::vector<U>& ids,int what,T now){
      for(U v:ids)if(v&token)set(T(v),what,now);
   }
   void begin(T id,bool warmup,int kind){
      if(!widths.empty()){
         assert(id<widths.size());
         badBranch+=int(widths[id].kind)!=kind;totalBranch+=widths[id].kind!=7;
      }
      if(warmup)return;
      if(!hot)hot=id;
      high=id;
   }
   void parent(T i,int reg){
      assert(reg>=0&&reg<2048);
      if(owner[reg]){
         auto& e=edges.at(i);assert(e.n<4);e.ids[e.n++]=owner[reg];
      }
   }
   void writer(T i,int reg){
      assert(reg>=0&&reg<2048);
      owner[reg]=i;
   }
   void execute(T i,T now,bool load,bool branch){
      time.at(i).exec=now;time.at(i).load=load;
      auto& e=edges.at(i);
      for(int j=0;j<e.n;j++){
         auto&q=time.at(e.ids[j]);if(!q.load||q.use)continue;
         assert(q.done&&q.done<=now);
         q.use=now;q.child=i;q.kind=load?1:branch?2:3;
      }
   }
   void issue(T i,T now,U address){
      if(!widths.empty())assert(widths.at(i).addr==address&&widths[i].bytes);
      auto&q=time.at(i);assert(!q.issue);q.issue=now;
   }
   int packet(const std::vector<U>&ids,T now){
      packets++;
      int source=5;
      bool marked=false;firstLeader=0;
      for(U k:ids)if(k&token){
         auto&q=time.at(T(k));marked=true;if(!firstLeader)firstLeader=T(k);
         if(!q.respond){assert(q.channel);set(T(k),5,now);}
         if(!q.receipt)q.receipt=now;
         assert((q.origin==5)==bool(q.channel));
         assert(q.origin==3||q.origin==4||q.origin==5);
         source=q.origin;
      }
      if(!marked)absent++;
      return marked?source:6;
   }
   bool assign(T i,const std::vector<U>&ids,int source,T now,bool warmup,U delta){
      auto&q=time.at(i);assert(q.issue&&q.issue<now&&!q.deliver);
      if(q.match)return false;
      bool own=std::find(ids.begin(),ids.end(),token|U(i))!=ids.end();
      if(source==3&&!widths.empty()&&!warmup){
          assert(firstLeader&&widths[firstLeader].bytes);
          assert((widths[firstLeader].addr^widths[i].addr)==delta);
      }
      if(!warmup&&!own){
         if(tagged==1)return false;
         if(tagged==2&&source!=4)return false;
         if(tagged==3&&source!=4&&(source!=3||delta>=8))return false;
         if(tagged==4&&(!q.start||q.start+2>now))return false;
         if(tagged==5&&!q.lookup)return false;
         if(tagged==6&&source==5)return false;
         if(tagged==7&&source==3)return false;
         if(tagged==8&&source==4)return false;
         if(tagged==9&&source!=4&&(!q.start||delta>=8))return false;
         if(tagged==10&&source!=4&&(delta||!q.start))return false;
         if(tagged==11&&source!=4&&(source!=3||delta>=8||!q.start||q.issue+2>now))return false;
         if(tagged==12&&source!=4&&(source!=3||!q.start||q.issue+2>now))return false;
      }
      if(!warmup&&!own&&tagged>=13&&source!=4){
         if(source!=3||!q.start||q.issue+2>now)return false;
         auto&s=widths.at(firstLeader);auto&t=widths.at(i);
         if(tagged==13&&(!s.same(t,8)||s.stores!=t.stores))return false;
         if(tagged==14&&(!s.same(t,16)||s.stores!=t.stores))return false;
         if(tagged==15&&(!s.same(t,16)||s.version!=t.version))return false;
         if(tagged==16&&(!s.includes(t)||s.stores!=t.stores))return false;
      }
      q.snap=(q.start?1:0)+(q.lookup?2:0)+(q.respond?4:0);
      q.delta=T(delta);assert(delta<64);
      q.match=now;q.source=source;q.own=own;q.leader=firstLeader;
      q.ready=warmup?now:std::max(now,q.issue+floor);
      return true;
   }
   void finish(T i,T now){
      auto&q=time.at(i);assert(q.match&&q.ready<=now&&!q.deliver);
      q.deliver=now;
   }
   void end(){
      assert(hot&&high>=1000000);
      if(causal.level)std::printf("CAUSAL %u %u\n",causal.dynamic,causal.blocked);
      if(auto*out=std::getenv("WATCH_STAGES")){
         auto*file=std::fopen(out,"wb");assert(file);
         for(T i=0;i<1000000;i++){
            auto& q=time.at(i);
            Stage s{q.exec,q.done,q.issue,q.start,q.accept,q.respond,q.receipt,q.deliver,q.use,q.child,q.source,q.own,q.leader};
            assert(std::fwrite(&s,sizeof(s),1,file)==1);
         }
         assert(std::fclose(file)==0);
      }
      auto*path=std::getenv("WATCH_LOG");assert(path);auto*f=std::fopen(path,"wb");assert(f);
      for(T i=hot;i<=high;i++){
          auto&q=time[i];if(!q.issue)continue;
          Sample s{i,q.issue,q.start,q.lookup,q.respond,q.match,q.deliver,q.done,q.use,q.child,q.source,q.own,q.kind,q.origin,q.snap,q.delta,q.receipt,q.channel,q.accept,q.leader};
          assert(std::fwrite(&s,sizeof(s),1,f)==1);
      }
      assert(std::fclose(f)==0);
      if(!widths.empty())std::printf("WIDTH %u %u\n",badBranch,totalBranch);
      std::printf("WATCH %u %u %u %u %u %u %u %u %u\n",hot,high,busy,maxready,packets,absent,peak,pairs,named);
   }
};
#ifndef SCORE_ONLY
inline State state;
#endif
}
