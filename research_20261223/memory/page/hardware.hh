#pragma once
#include "../qsample.h"
#include <unordered_map>
#include <map>
#include <queue>
#include <string>
using N=long long;
using Counts=map<string,N>;
struct Table{
    vector<pair<u64,int>> tags;
    int sets,ways,clock=0;
    Table(int sz,int w):tags(sz,{~0ULL,0}),sets(sz/w),ways(w){}
    bool hit(u64 a,bool install){
       int b=(a%sets)*ways,v=b;
       for(int j=b;j<b+ways;j++){
          auto& p=tags[j];
          if(p.first==a){p.second=++clock;return true;}
          if(p.second<tags[v].second)v=j;
       }
       if(install)tags[v]={a,++clock};
       return false;
    }
};
struct Unit{
    struct Miss{int t,release,depth,owner;bool store;};
    using Job=pair<int,u64>;
    Table dtlb{96,6},stlb{1536,12};
    unordered_map<u64,Miss> busy;
    priority_queue<Job,vector<Job>,greater<Job>> fills;
    vector<int> walks;
    int walktime=0;
    explicit Unit(int N,int D):walks(N),walktime(D){}
    void complete(int t){
       while(!fills.empty()&&fills.top().first<=t){
          auto [a,page]=fills.top();fills.pop();auto e=busy.at(page);
          require(e.release==a,"release");
          if(e.depth==2)stlb.hit(page,true);
          dtlb.hit(page,true);busy.erase(page);
       }
    }
    Miss get(int t,u64 page,int n,bool write){
       if(auto it=busy.find(page);it!=busy.end())return it->second;
       if(dtlb.hit(page,false))return {t,t+1,0,n,write};
       int d=stlb.hit(page,false)?1:2;
       int ready=t+10;
       if(d==2){
          auto lane=min_element(walks.begin(),walks.end());
          if(!walks.empty())ready=max(*lane,ready);
          ready+=walktime;
          if(!walks.empty())*lane=ready;
       }
       Miss m{t,ready,d,n,write};busy[page]=m;fills.push({ready,page});return m;
    }
};
