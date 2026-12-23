#pragma once
// Diagnostics only. What is missed by isolated latency reduction labels?
#include "../frontier/cut/service.hh"
using namespace cut;
struct Episode {
  Graph& g;
  int warm,n;
  vector<int> orig,price,single,restore,head,ids,slack,fast,deadline;
  int span=0,total=0,gain=0;
  Episode(Graph& g,int warm,bool full=false):g(g),warm(warm),n(g.n),orig(n+1),price(n+1),single(n+1),restore(n+1),head(n+1),slack(n+1),fast(n+1),deadline(n+1){
     total=g.times[n].ret;span=total-g.times[warm].ret;
     for(int i=warm+1;i<=n;i++){
        auto& r=g.recs[i];orig[i]=r.lat;
        if(r.lat<=4)continue;
        price[i]=full?r.lat-4:discount(r);ids.push_back(i);
        int floor=max(g.times[i-1].ret,i>g.width?g.times[i-g.width].ret+1:0);
        head[i]=max(0,g.times[i].done-floor);
     }
     if(!full)impact(g,warm+1,n,single,false);
     for(int i:ids)g.recs[i].lat=orig[i]-price[i];
     gain=total-replay();assert(gain>=0);
     restoration();
     for(int i:ids)g.recs[i].lat=orig[i];
     int check=replay();assert(check==total);
     if(getenv("RANK"))restoration(true);
  }
  int replay(){
     for(int i=warm+1;i<=n;i++)g.times[i]=g.step(i,g.times);
     return g.times[n].ret;
  }
  // Revert one accelerated issue-to-completion latency to baseline.
  // In a max-plus DAG, the longest path through that edge changes by exactly price[i].
  void restoration(bool baseline=false){
     vector<Time> tail(n+1);
     int all=g.times[n].ret;
     for(int i=n;i>warm;i--){
        auto& a=tail[i];auto& r=g.recs[i];
        tail[i-1].ret=max(tail[i-1].ret,a.ret);
        tail[i-g.width].ret=max(tail[i-g.width].ret,a.ret+1);
        a.done=max(a.done,a.ret);
        int issue=g.times[i].ren+2;
        for(int j=0;j<r.parents;j++){
          int k=r.producer[j];tail[k].done=max(tail[k].done,a.done+r.lat);
          issue=max(issue,g.times[k].done);
        }
        if(r.store)tail[r.store].done=max(tail[r.store].done,a.done+1);
        g.each_fill(r,[&](int p,int delay){tail[p].done=max(tail[p].done,a.done+delay);});
        a.ren=max(a.ren,a.done+2+r.lat);
        if(g.recs[i-1].miss)tail[i-1].done=max(tail[i-1].done,a.ren+g.redirect);
        tail[i-1].ren=max(tail[i-1].ren,a.ren);
        tail[i-g.width].ren=max(tail[i-g.width].ren,a.ren+1);
        if(i>g.rob)tail[i-g.rob].ret=max(tail[i-g.rob].ret,a.ren+1);
        assert(issue+r.lat+a.done<=all);
        if(price[i]){
           int spare=all-issue-r.lat-a.done;
           (baseline?slack:fast)[i]=spare;
           if(!baseline){restore[i]=max(0,price[i]-spare);deadline[i]=all-a.done;}
        }
     }
     int count=0;
     if(!baseline&&getenv("CHECK"))for(int i:ids)if((scramble(i)%211==0||(!single[i]&&restore[i]))&&count<6){
        g.recs[i].lat=orig[i];
        int t=replay();
        assert(t==all+restore[i]);
        g.recs[i].lat=orig[i]-price[i];
        count++;
     }
  }
  template<class Rule> void test(const string& id,const string& policy,Rule mark){
     long chosen=0,cost=0,c1=0,c2=0,c3=0,inds=0,rev=0,hid=0,hcost=0,headless=0;
     for(int i:ids){
       if(!mark(i))continue;
       chosen++;cost+=price[i];
       c1+=orig[i]==13;c2+=orig[i]==42;c3+=orig[i]==170;
       inds+=single[i];rev+=restore[i];hid+=!single[i]&&restore[i];hcost+=!single[i]?restore[i]:0;
       headless+=!head[i]&&restore[i];
       g.recs[i].lat=orig[i]-price[i];
     }
     int actual=total-replay();assert(actual>=0&&actual<=gain);
     for(int i:ids)g.recs[i].lat=orig[i];
     cout<<id<<","<<n-warm<<","<<policy<<","<<span<<","<<gain<<","<<ids.size()<<","<<chosen<<","<<cost<<","<<c1<<","<<c2<<","<<c3
         <<","<<inds<<","<<rev<<","<<hid<<","<<hcost<<","<<headless<<","<<actual<<endl;
  }
  void evaluate(const string& id){
    if(getenv("BOUND")){
       vector<int> chosen(n+1);
       for(int i=warm+1;i<=n;i++){
           auto candidate=g.step(i,g.times);
           if(price[i]&&candidate.done>deadline[i]){
              g.recs[i].lat=orig[i]-price[i];
              candidate=g.step(i,g.times);
              assert(candidate.done<=deadline[i]);chosen[i]=1;
           }
           assert(!restore[i]||chosen[i]);g.times[i]=candidate;
       }
       assert(g.times[n].ret==total-gain);
       if(getenv("CHECK")){
          int count=0;
          for(int i:ids)if(chosen[i]&&!restore[i]&&count<3){
             g.recs[i].lat=orig[i];
             int t=replay();assert(t>total-gain);
             g.recs[i].lat=orig[i]-price[i];count++;
          }
       }
       for(int i:ids)g.recs[i].lat=orig[i];
       test(id,"all",[](int){return true;});
       test(id,"lower",[&](int i){return restore[i]>0;});
       test(id,"upper",[&](int i){return chosen[i];});
       return;
    }
    test(id,"all",[](int){return true;});
    test(id,"isolated",[&](int i){return single[i]>0;});
    test(id,"zero",[&](int i){return !single[i];});
    test(id,"reverse",[&](int i){return restore[i]>0;});
    test(id,"union",[&](int i){return restore[i]||single[i];});
    test(id,"hidden",[&](int i){return !single[i]&&restore[i];});
    test(id,"head",[&](int i){return head[i]>0;});
    // Match reverse set's number of selected requests in each latency class.
    vector<int> byclass[256];int want[256]{};
    for(int i:ids){byclass[orig[i]].push_back(i);want[orig[i]]+=restore[i]>0;}
    vector<int> tag(n+1);
    auto rank=[&](string name,auto key){
       fill(tag.begin(),tag.end(),0);
       for(int t:{13,42,170}){
          auto& q=byclass[t];
          partial_sort(q.begin(),q.begin()+want[t],q.end(),[&](int i,int j){
             auto a=key(i),b=key(j);return a==b?scramble(i^173)>scramble(j^173):a>b;
          });
          for(int i=0;i<want[t];i++)tag[q[i]]=1;
       }
       test(id,name,[&](int i){return tag[i];});
    };
    if(getenv("RANK")){
       for(int budget:{-1,10,30,50}){
          if(budget>=0)for(int t:{13,42,170})want[t]=byclass[t].size()*budget/100;
          string prefix=budget<0?"equal_":"p"+to_string(budget)+"_";
          rank(prefix+"random",[](int){return 0;});
          rank(prefix+"single",[&](int i){return single[i];});
          rank(prefix+"slack",[&](int i){return -slack[i];});
          rank(prefix+"single_slack",[&](int i){return std::pair(single[i],-slack[i]);});
          rank(prefix+"fast",[&](int i){return -fast[i];});
          rank(prefix+"single_fast",[&](int i){return std::pair(single[i],-fast[i]);});
          rank(prefix+"paired",[&](int i){return std::tuple(single[i]+restore[i],single[i],-slack[i]);});
       }
       return;
    }
    rank("same_random",[](int){return 0;});
    rank("same_single",[&](int i){return single[i];});
    rank("same_stall",[&](int i){return head[i];});
    rank("same_both",[&](int i){return 10000*single[i]+min(9999,head[i]);});
  }
};
