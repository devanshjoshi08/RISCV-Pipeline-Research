#pragma once
// Stream-level service model. It isolates a shared traffic bottleneck,
// not an estimate of IPC. Unknown paths have parameterized durations.
// Each accepted history update occupies one step. Retire strictly in order.
namespace traffic {
struct Event{int n;bool conditional,wrong;};
inline std::vector<Event> trace;
struct Count {
 long cycles=0,events=0,conditions=0,misses=0,issued=0,wrong=0,training=0;
 long predictread=0,trainread=0,repairread=0,writes=0,hit=0,stall=0,full=0;
 long trainstall=0,repairwait=0,conflict=0,cancel=0,waitwrong=0,requests=0;
 long groupstart=0,trainedconditions=0,repairspan=0;
 long drop=0,reuse=0,localtrain=0,current=0,merged=0;
 void print(){
    for(long v:{cycles,events,conditions,misses,issued,wrong,training,predictread,trainread,repairread,writes,hit,stall,full,trainstall,repairwait,conflict,cancel,waitwrong,requests,groupstart,trainedconditions,repairspan,drop,reuse,localtrain,current,merged})
       printf(",%ld",v);
 }
};
struct Stream{
 int active=-1,queued=-1,due=0,prev=-1;
 bool have(int g,int now){
   if(active==g)return true;
   if(queued==g&&due<=now){prev=active;active=g;queued=-1;return true;}
   return false;
 }
 int request(int pos,int lead,int group,bool active_ok){
    int g=pos/group;if(queued>=0)return -1;
    if(!active_ok)return g;
    return pos%group>=group-lead?g+1:-1;
 }
 void issue(int g,int now,int delay){assert(queued<0);queued=g;due=now+delay;}
};
struct Model{
 int Q,lag,W,delay,recovery,hidden,consume,extra,burst,shortcache,group=8;
 // consume 0 separate streaming read resources, 1 shared streaming,
 // 2 ideal per-update FTQ training outside this raw resource.
 Count run(int first){
   int now=0,c=0,p=0,good=0,badtime=-1,ready=-1,repair=-1,write=-1;
   int times[512]{};bool start=false;Count stat;
   Stream front,train;
   front.active=0;train.active=0;
   // The all-zero history and first groups need no cold prefetch.
   int lead=std::min(group-1,delay+2);
   bool instant=delay==0;
   while(good<int(trace.size())){
      if(!start&&trace[good].n>=first){start=true;stat={};}
      stat.cycles++;
      assert(now<300000000&&p>=good&&good>=c&&p-c<=Q);
      bool resolving=badtime>=0&&now==badtime;
      if(resolving){
         stat.repairspan+=p-good;
         p=good;int target=p/group;
         // A word ending last cycle includes at least one squashed symbol.
         // Correct prefix lanes are recovered from FTQ sideband, including
         // after a cold repair. Do not let this write occupy the port.
         if(write==now){write=-1;stat.drop++;}
         // Only deep words older than current and immediately prior are
         // staged by forward prefetch and so survive same-group squashes.
         if(front.queued>=0){
             if(front.active==target&&front.queued==target+1)stat.reuse++;
             else{front.queued=-1;stat.cancel++;}
         }
         // Active and optional previous frames already hold all tap data.
         bool local=front.active==target;
         if(shortcache==1&&!local&&front.prev==target){local=true;front.active=target;front.prev=-1;}
         if(consume==1&&c==good)stat.current++;
         if(consume==1&&shortcache>=2&&!local){
            // A trainer frame holds all prior-group words AND its anchor.
            // The corrected prefix is delivered by FTQ, not trainer state.
            if(train.active==target||(train.queued==target&&train.due<=now)){
               local=true;stat.localtrain++;
               front.active=target;front.prev=-1;
               if(c==good)stat.merged++;
            }
         }
         if(local||instant){stat.hit+=local;ready=now+std::max(hidden,recovery);front.active=target;}
         else{repair=target;front.active=front.prev=-1;ready=-1;}
      }
      bool behind=badtime>=0&&now<badtime;
      bool restoring=badtime>=0&&now>=badtime;
      bool commit_enable=!burst||!(now&1);
      // Shared single issue for 30 old words. Words -1 and 0 come from
      // preceding/current group staging. One group write blocks this port.
      bool blocked=write==now;
      if(blocked)stat.writes++;
      if(repair>=0&&!blocked){
         stat.repairread++;stat.requests++;blocked=true;
         ready=std::max(badtime+hidden,now+delay+recovery);
         front.issue(repair,now,delay);repair=-1;
      }
      bool f=front.have(p/group,now);
      bool t=train.have(c/group,now);
      int needp=front.request(p,lead,group,f);
      int needc=train.request(c,lead,group,t);
      if(restoring&&(repair>=0||ready<0))needp=-1;
      if(!instant&&needp>=0){
         stat.requests++;
         if(blocked)stat.conflict++;
         else{front.issue(needp,now,delay);stat.predictread++;blocked=true;}
      }
      if(!instant&&consume!=2&&needc>=0){
         stat.requests++;
         if(blocked&&consume==1)stat.conflict++;
         else{train.issue(needc,now,delay);stat.trainread++;}
      }
      if(commit_enable){
         for(int lane=0;lane<1+burst&&c<good&&times[c&511]<=now;lane++){
           if(consume!=2&&!instant&&!train.have(c/group,now)){stat.trainstall++;break;}
           stat.trainedconditions+=trace[c].conditional;
           c++;stat.training++;
         }
      }
      if(restoring&&(ready<0||now<ready)){stat.repairwait++;now++;continue;}
      if(!instant&&!f){stat.stall++;stat.waitwrong+=behind;now++;continue;}
      if(p-c==Q){stat.full++;now++;continue;}
      if(instant)front.active=p/group;
      stat.issued++;stat.groupstart+=p%group==0;
      if(behind){
         p++;stat.wrong++;
      }else{
         auto e=trace[good];
         if(!restoring&&e.wrong){
            // A mispredicted event occupies an actual lane, then is
            // re-inserted once corrected. Wrong-path occupancy is bounded.
            stat.misses++;badtime=now+W+1;p++;
         }else{
            if(restoring){assert(e.wrong);badtime=-1;ready=-1;}
            times[good&511]=now+(restoring?1:lag);
            p++;good++;stat.events++;stat.conditions+=e.conditional;
         }
      }
      if(p%group==0)write=now+1;
      now++;
   }
   return stat;
 }
 void print(const char*name,int first){
    auto st=run(first);
    printf("TAPSIM,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d",name,Q,lag,W,delay,recovery,hidden,consume,burst,shortcache,group);
    st.print();printf("\n");
 }
};
inline void run(const char*name,int first){
 for(int test=0;test<6;test++){
    int q=test==3?32:128;
    int lag=test==4?160:test==3?24:64;
    int burst=test==5;
    int W=test==0?0:test==1?8:test==3?48:test==4?144:32;
    auto model=[&](int delay,int recovery,int slack,int stream=1,int cache=0,int group=8){
       Model{q,lag,W,delay,recovery,slack,stream,0,burst,cache,group}.print(name,first);
    };
    // Anchor timing sweeps. A hidden budget is charged to all methods.
    model(0,0,0);
    model(0,0,2);
    model(1,0,0);model(2,0,0);
    model(1,1,0);model(2,1,0);model(2,1,2);
    model(2,1,2,0);model(2,1,2,2);
    model(2,1,2,1,1);
    model(4,1,2);model(4,1,2,0);
    model(2,1,2,1,2); // additional trainer-to-redirect bypass.
    model(2,1,2,1,0,16); // sensitivity only, storage and timing differ.
    model(2,1,2,1,0,4);
 }
}
}
