#pragma once
#include <set>
#include "common.hh"
struct Activity{
 unsigned heads=0,tails=0,batches=0,forced=0,active=0,peak=0,stale=0;
};
// l and exact distances externally provided by deterministic eager transcript.
// Only fetch callback makes the exact key visible to the controller.
template<class Head,class Fetch,class Expand>
static Activity bounded(const Transcript&t,size_t ef,int k,int width,size_t limit,int mode,Head head,Fetch fetch,Expand expand){
 using Node=pair<Key,Key>;
 set<Key> exact,pending;
 set<Node> coarse;
 Activity a;
 auto cutoff=[&](){return exact.size()<ef?inf:*exact.rbegin();};
 auto add=[&](Key key){
    if(key>cutoff())return;
    exact.insert(key);pending.insert(key);
    if(exact.size()>ef){auto old=*exact.rbegin();exact.erase(old);pending.erase(old);}
 };
 auto trim=[&](){while(!coarse.empty()&&coarse.rbegin()->first>cutoff()){coarse.erase(prev(coarse.end()));a.stale++;}};
 auto fire=[&](Key stop,bool forced){
   ensure(!coarse.empty()&&coarse.begin()->first<=stop,"empty refinement");
   a.batches++;a.forced+=forced;
   if constexpr(requires{fetch.batch();})fetch.batch();
   for(int j=0;j<width&&!coarse.empty()&&coarse.begin()->first<=stop;j++){
      auto p=coarse.begin();Key key=p->second;coarse.erase(p);
      fetch(key.second);a.tails++;
      add(key);
   }
   trim();
 };
 add(t.steps[0].current);
 size_t index=0;
 while(!coarse.empty()||!pending.empty()){
   Key candidate=pending.empty()?inf:*pending.begin();
   if(!coarse.empty()&&coarse.begin()->first<=candidate){
      fire(candidate,false);continue;
   }
   ensure(index<t.steps.size()&&t.steps[index].current==candidate,"expansion diverged");
   pending.erase(candidate);expand(candidate.second);
   auto& root=t.steps[index++];
   for(auto& neighbor:root.discovered){
      Key key=neighbor.value;
      head(key.second);a.heads++;
      Key low{neighbor.bound[k],key.second};
      if(low>cutoff())continue;
      if(mode==0){fetch(key.second);a.tails++;add(key);}
      else coarse.emplace(low,key);
      if(mode==2&&coarse.size()>limit)fire(inf,true);
      a.peak=max(a.peak,unsigned(coarse.size()));
      a.active=max(a.active,unsigned(coarse.size()+pending.size()));
   }
   if(mode==1)while(!coarse.empty())fire(inf,true);
 }
 ensure(index==t.steps.size(),"undershot expansions");
 ensure(exact.size()==t.final.size()&&equal(exact.rbegin(),exact.rend(),t.final.begin()),"result differs");
 return a;
}
