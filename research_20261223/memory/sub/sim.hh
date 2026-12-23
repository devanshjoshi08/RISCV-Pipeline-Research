#pragma once
#include "program.hh"
#include <queue>
namespace sub {
enum Mode {Block=0,Local=1,Backoff=2,Direct=3};
struct Score {
   int loads=0,stores=0,prim=0,second=0,hr=0,full=0,over=0,multi=0,peak=0,blocked=0,main=0,forward=0,attempts=0,clock=0;
   int groups=0,waiters=0,ab8=0,ab16=0,ab32=0,excess=0,maxline=0,waitAgain=0,skips=0;
   long long q=0,prior=0;
};
struct Slot{
   U line=0;
   int returned=0,arrive=0;
   bool live=false;
   vector<int>direct,retry;
};
struct Ready{
   int issue=0;
   unsigned short left=0;
   bool ready=false,done=false,overflow=false;
};
template<class T>using Queue=priority_queue<T,vector<T>,greater<T>>;
struct Bucket{
   vector<int> dispatch,complete,response,filled,backoff;
};
struct Machine{
   Program& p;
   int mode,cap,entries,rob=512,lq=192,sq=114,resp=3,delay=8,dram=170;
   bool alloc=true,forward=false;
   vector<Ready>state;
   vector<Bucket>schedule{512};
   vector<Slot>slots;
   Cache<64,12>l1;
   Cache<2048,10>l2;
   Cache<2048,16>l3;
   Queue<int>loads,stores,other,responses,refused;
   deque<int>fills;
   int now=0,retired=0,renamed=0,gate=0,loadcount=0,storecount=0,active=0,halt=-1;
   int begin=0;
   Score s;
   Machine(Program& p,int mode,int cap,int entries):p(p),mode(mode),cap(cap),entries(entries),state(p.n+1),slots(entries){
      for(int i=1;i<=p.n;i++)state[i].left=p.a[i].parents;
      if(getenv("RESP"))resp=atoi(getenv("RESP"));
      if(getenv("ROB"))rob=atoi(getenv("ROB"));
      if(getenv("LQ"))lq=atoi(getenv("LQ"));
      if(getenv("SQ"))sq=atoi(getenv("SQ"));
      if(getenv("DELAY"))delay=atoi(getenv("DELAY"));
      if(getenv("DRAM"))dram=atoi(getenv("DRAM"));
      if(getenv("NO_STORE"))alloc=false;
      if(getenv("FORWARD"))forward=true;
      assert(entries>0&&cap>0&&resp>0&&delay>0&&delay<512&&dram>60&&dram<512);
   }
   Bucket& future(int delta){assert(delta>0&&delta<512);return schedule[(now+delta)&511];}
   void queue(int i){
      auto&x=p.a[i];auto&r=state[i];assert(r.ready&&!r.left&&!r.done);
      if(x.load)loads.push(i);else if(x.store)stores.push(i);else other.push(i);
   }
   void complete(int i){
      auto&r=state[i];auto&x=p.a[i];assert(!r.done&&r.ready&&!r.left);
      r.done=true;
      if(x.miss){assert(gate==INT_MAX);gate=now+10;}
      for(int h=x.link;h;h=p.edges[h].link){
          int j=p.edges[h].target;assert(state[j].left);
          auto&z=state[j];if(!--z.left&&z.ready)queue(j);
      }
   }
   void fill(int id){
      auto&slot=slots[id];assert(slot.live&&slot.arrive<=now);
      U line=slot.line;slot.live=false;slot.returned=now;active--;if(id==halt)halt=-1;
      l1.access(line);l2.access(line);l3.access(line);
      int m=int(slot.direct.size()+slot.retry.size());
      s.groups++;s.waiters+=m;s.maxline=max(s.maxline,m);
      s.ab8+=m>8;s.ab16+=m>16;s.ab32+=m>32;s.excess+=max(0,m-8);
      for(int i:slot.direct){
         int delay=state[i].issue+5-now;
         if(delay>0)future(delay).response.push_back(i);else responses.push(i);
      }
      for(int i:slot.retry)loads.push(i);
      slot.direct.clear();slot.retry.clear();
   }
   void wake(){
      auto& b=schedule[now&511];
      for(int i:b.dispatch){auto&r=state[i];r.ready=true;if(!r.left)queue(i);}
      for(int i:b.complete)complete(i);
      for(int i:b.response)responses.push(i);
      for(int i:b.backoff)loads.push(i);
      for(int j:b.filled)fills.push_back(j);
      b.complete.clear();b.dispatch.clear();b.response.clear();b.filled.clear();b.backoff.clear();
      if(!fills.empty()){int id=fills.front();fills.pop_front();fill(id);}
      for(int j=0;j<resp&&!responses.empty();j++){int i=responses.top();responses.pop();complete(i);}
      s.q+=responses.size();
   }
   void commit(){
      for(int k=0;k<8&&retired<renamed&&state[retired+1].done;k++){
         auto&x=p.a[++retired];
         if(x.load){loadcount--;s.loads++;}
         if(x.store){
            storecount--;s.stores++;
            if(alloc){U line=x.store>>6;if(find(line)<0){l1.access(line);l2.access(line);l3.access(line);}}
         }
         if(retired==p.warm){begin=now;s={};}
      }
   }
   void rename(){
      for(int k=0;k<6&&renamed<p.n&&renamed-retired<rob&&gate<=now;k++){
         auto&x=p.a[renamed+1];
         if((x.load&&loadcount>=lq)||(x.store&&storecount>=sq))break;
         loadcount+=bool(x.load);storecount+=bool(x.store);
         future(2).dispatch.push_back(++renamed);
         if(x.miss)gate=INT_MAX;
      }
   }
   int find(U line)const{
       for(int j=0;j<entries;j++)if(slots[j].live&&slots[j].line==line)return j;
       return -1;
   }
   int vacant()const{for(int j=0;j<entries;j++)if(!slots[j].live)return j;return -1;}
   void read(int i){
      auto& x=p.a[i];auto&r=state[i];U line=x.load>>6;
      s.attempts++;
      if(forward&&x.writer>retired&&p.a[x.writer].store==x.load){
         s.forward++;future(5).response.push_back(i);return;
      }
      if(l1.hit(line)){s.hr++;l1.access(line);future(5).response.push_back(i);return;}
      int k=find(line);
      if(k<0){
         k=vacant();
         if(k<0){refused.push(i);s.full++;return;}
         auto&slot=slots[k];assert(!slot.live&&slot.direct.empty()&&slot.retry.empty());
         int latency=dram;
         if(l2.hit(line)){latency=15;l2.access(line);}else if(l3.hit(line)){latency=60;l3.access(line);}
         slot.line=line;slot.live=true;slot.arrive=now+latency;
         s.prim++;active++;s.peak=max(s.peak,active);
         future(latency).filled.push_back(k);
      }else{
         if(mode!=Direct&&int(slots[k].direct.size())>=cap){
            s.over++;s.multi+=!r.overflow;s.waitAgain+=r.overflow;r.overflow=true;
            if(mode==Backoff)future(delay).backoff.push_back(i);
            else{
               slots[k].retry.push_back(i);
               if(mode==Block){assert(halt<0);halt=k;}
            }
            return;
         }
         s.second++;
      }
      r.issue=now;slots[k].direct.push_back(i);
   }
   void issue(){
      int lp=3,sp=2;
      for(int j=0;j<6;j++){
         int i=INT_MAX,kind=0;
         if(!other.empty())i=other.top();
         if(sp&&!stores.empty()&&stores.top()<i){i=stores.top();kind=1;}
         if(lp&&halt<0){
            if(!loads.empty()&&loads.top()<i){i=loads.top();kind=2;}
            if(!refused.empty()&&refused.top()<i){
               int k=refused.top();U line=p.a[k].load>>6;
               if(active<entries||l1.hit(line)||find(line)>=0){i=k;kind=3;}
            }
         }
         if(i==INT_MAX)break;
         if(kind>=2){
            (kind==2?loads:refused).pop();lp--;read(i);
         }else{
            if(kind){sp--;stores.pop();}else other.pop();
            future(p.a[i].latency).complete.push_back(i);
         }
      }
   }
   Score run(){
      for(now=0;retired<p.n;now++){
         wake();commit();rename();issue();s.blocked+=halt>=0;s.main+=active==entries;
         s.prior+=active;
         assert(active<=entries&&active>=0&&loadcount<=lq&&storecount<=sq);
         if(now>p.n*512LL)throw runtime_error("no progress");
      }
      assert(!active&&!loadcount&&!storecount&&loads.empty()&&refused.empty()&&responses.empty());
      s.clock=now-1-begin;return s;
   }
};
}
