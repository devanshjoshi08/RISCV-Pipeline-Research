#pragma once
// Frozen cause labels from no-prediction shadow schedule. Independent replay of helpermem.
#include "writemodel.hh"
enum Reason {OnTime=1,OldStore=2,PrimaryData=4,PrimaryRfo=8,Miss=16};
struct CauseStudy {
   Graph& g;Replay& raw;int n,warm;
   vector<int> actual,optimistic,line;
   vector<B> category;
   CauseStudy(Graph&g,Replay& r):g(g),raw(r),n(r.n),warm(r.warm),actual(n+1),optimistic(n+1),line(n+1),category(n+1){}
   template<typename F> void run(string id,int gated,int request,int allowed,F at){
      int barrier=0,grants=0,loads=0,ready=0,store=0,prior=0,rfo=0,primary=0,equal=0,invert=0;
      for(int i=1;i<=n;i++){
         auto& r=g.recs[i];auto& x=raw.m[i];auto t=g.step(i,g.times);
         if(g.recs[i-1].miss)barrier=i;
         bool assist=i>warm;
         int issue=t.ren+2;
         int launch=assist?g.times[i-384].ren:issue;
         if(gated&&assist)launch=max(launch,barrier==i?t.ren:g.times[barrier].ren);
         int guard=launch;
         for(int k=0;k<r.parents;k++){
            int p=r.producer[k];issue=max(issue,g.times[p].done);
            launch=max(launch,optimistic[p]);guard=max(guard,actual[p]);
         }
         if(!assist)launch=guard=issue;
         assert(launch<=guard&&guard<=issue);
         if(!x.read){
             int alu=min(1,int(r.lat));
             actual[i]=assist?min(t.done,guard+alu):t.done;
             optimistic[i]=assist?min(t.done,launch+alu):t.done;
         }else{
             int done=max(issue+4,launch+r.lat),writes=0,response=launch+r.lat;
             bool covers=r.fill&&r.fillDelay&&x.oldest>=r.fill&&(x.address&63)+x.read<=64;
             for(int j=x.begin;j<x.limit;j++){
                int p=raw.producers[j];
                done=max(done,g.times[p].done+1);writes=max(writes,actual[p]+1);
             }
             int rdy=0,rdyS=0,source=0;
             if(!covers)g.each_fill(r,[&](int p,int d){
                done=max(done,g.times[p].done+d);
                int hit=d?g.times[p].done+d:(request?line[p]:actual[p]);
                // Sensitivity: this nominal secondary request can acquire an
                // outstanding line directly at its designated service latency.
                if(request>=2){
                   int restarts=launch+(d?d+int(!raw.m[p].read):g.recs[p].lat);
                   if(restarts<hit){hit=restarts;invert+=assist&&r.lat==4;}
                }
                if(d)rdyS=max(rdyS,hit);else if(hit>rdy){source=p;rdy=hit;}
             });
             t.done=done;t.ret=max(done,g.times[i-1].ret);
             if(i>g.width)t.ret=max(t.ret,g.times[i-g.width].ret+1);
             line[i]=max({response,rdy,rdyS});
             actual[i]=min(done,max(line[i],writes));
             if(assist){
                loads++;
                if(!allowed){
                   if(r.lat>4)category[i]=Miss;
                   else if(actual[i]<=response)category[i]=OnTime;
                   else if(writes>=line[i])category[i]=OldStore;
                   else if(rdyS>=rdy)category[i]=PrimaryRfo;
                   else category[i]=PrimaryData;
                }
                switch(category[i]){
                   case Miss:primary++;break;
                   case OnTime:ready++;break;
                   case OldStore:store++;break;
                   case PrimaryRfo:rfo++;break;
                   case PrimaryData:prior++;equal+=raw.m[source].address==x.address;break;
                }
             }
             bool can=assist&&(allowed&category[i]);
             optimistic[i]=can?min(actual[i],max(guard,at(i,actual))+1):actual[i];
             grants+=optimistic[i]<actual[i];
         }
         g.times[i]=t;
      }
      cout<<id<<","<<gated<<","<<request<<","<<allowed<<","<<g.times[n].ret-g.times[warm].ret<<","<<loads
          <<","<<grants<<","<<ready<<","<<store<<","<<prior<<","<<rfo<<","<<primary<<","<<equal<<","<<invert<<endl;
   }
};
