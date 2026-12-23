// Timing sensitivities for store communication in hypothetical lookahead execution.
// Ground truth dependence is supplied. No speculation-safety, issue-port or IPC claim.
#include "writemodel.hh"
enum Kind{DEMAND,LINE,ONLYFILL,ONLYSTORE,BYTE,SHADOW,MERGE,S32,S128,L8,L16,RESET,BYPASS,BYPASSHOT,BYPASSMISS,LIMIT};
const char* label[]={"demand","line","fill","store","byte","shadow","merge","s32","s128","l8","l16","reset","bypass","hot","miss"};
struct Assist {
   Graph& g;Replay& raw;int n,warm;
   vector<int> val,guess,stores;
   Assist(Graph&g,Replay& r):g(g),raw(r),n(r.n),warm(r.warm),val(n+1),guess(n+1),stores(n+1){
       for(int i=1;i<=n;i++)stores[i]=stores[i-1]+bool(raw.m[i].write);
   }
   void run(string id,int exact,int gated,int mode){
      int barrier=0,grants=0,late=0,merge=0,clipped=0,loadcount=0,early=0,fwd=0,lost=0;
      U cache[16]{};int since[16]{};
      int banks=mode==L8?8:16;
      bool predict=mode==BYPASS||mode==BYPASSHOT||mode==BYPASSMISS;
      bool local=mode>=SHADOW,skip=mode>=MERGE;
      bool st=mode!=ONLYFILL,fill=mode!=ONLYSTORE,bytes=mode>=BYTE;
      for(int i=1;i<=n;i++){
         auto& r=g.recs[i];auto& x=raw.m[i];
         auto t=g.step(i,g.times);
         if(g.recs[i-1].miss)barrier=i;
         int source=t.ren+2;
         bool helper=i>warm&&mode!=DEMAND;
         int trigger=helper?g.times[i-384].ren:t.ren;
         if(gated&&helper)trigger=max(trigger,barrier==i?t.ren:g.times[barrier].ren);
         int fire=trigger,guard=trigger;
         for(int k=0;k<r.parents;k++){
            int j=r.producer[k];source=max(source,g.times[j].done);
            fire=max(fire,predict?guess[j]:val[j]);
            guard=max(guard,val[j]);
         }
         if(!helper)fire=guard=source;
         assert(fire<=source&&guard<=source);
         if(x.read){
            loadcount+=i>warm;
            bool covered=r.fill>0&&r.fillDelay&&x.oldest>=r.fill&&((x.address&63)+x.read<=64);
            int done=max(source+4,fire+r.lat),response=fire+r.lat;
            if(r.store){
               if(!exact)done=max(done,g.times[r.store].done+1);
               if(st&&!bytes)response=max(response,g.times[r.store].done+1);
            }
            if(exact||bytes)for(int q=x.begin;q<x.limit;q++){
               int p=raw.producers[q];
               if(exact)done=max(done,g.times[p].done+1);
               if(!bytes)continue;
               bool visible=local;
               if(mode==S32||mode==S128)visible=stores[i-1]-stores[p]<(mode==S32?32:128);
               if(mode==L8||mode==L16){
                  U l=x.address>>6;int b=l%banks;
                  visible=(x.address&63)+x.read<=64&&cache[b]==l&&p>=since[b];
               }
               if(mode==RESET)visible=p>=barrier;
               if(helper&&g.times[p].done>val[p]){fwd+=visible;lost+=!visible;}
               response=max(response,(visible?val[p]:g.times[p].done)+1);
            }
            g.each_fill(r,[&](int p,int delay){
               if(exact<2||!covered)done=max(done,g.times[p].done+delay);
               if(fill&&!(skip&&covered))response=max(response,delay?g.times[p].done+delay:val[p]);
            });
            merge+=helper&&skip&&covered;
            t.done=done;
            t.ret=max(t.done,g.times[i-1].ret);
            if(i>g.width)t.ret=max(t.ret,g.times[i-g.width].ret+1);
            late+=helper&&response>fire+r.lat;
            clipped+=helper&&response>t.done;
            early+=helper&&r.lat>4&&fire<source;
            val[i]=helper?min(t.done,response):t.done;
            bool can=predict&&(mode==BYPASS||(mode==BYPASSHOT&&r.lat==4)||(mode==BYPASSMISS&&r.lat>4));
            guess[i]=can&&helper?min(val[i],guard+1):val[i];
            grants+=guess[i]<val[i];
         }else{
            val[i]=helper?min(t.done,guard+min(1,int(r.lat))):t.done;
            guess[i]=helper?min(t.done,fire+min(1,int(r.lat))):t.done;
            if(!predict)val[i]=guess[i];
         }
         g.times[i]=t;
         if(x.write&&(mode==L8||mode==L16)){
            for(U line=x.store_addr>>6;line<=((x.store_addr+x.write-1)>>6);line++){
               int b=line%banks;
               if(cache[b]!=line){cache[b]=line;since[b]=i;}
            }
         }
      }
      cout<<id<<","<<exact<<","<<gated<<","<<label[mode]<<","<<g.times[n].ret-g.times[warm].ret<<","<<loadcount
          <<","<<grants<<","<<late<<","<<merge<<","<<clipped<<","<<early<<","<<fwd<<","<<lost<<endl;
   }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm);
  Graph g(n,384,6,10,2);g.read(argv[1],!string(argv[1]).ends_with(".gz"),false);
  Replay raw(g,warm);raw.ingest(argv[1]);
  Assist p(g,raw);
  for(int gated:{0,1})for(int kind=DEMAND;kind<=MERGE;kind++)p.run(argv[2],0,gated,kind);
  for(int gated:{0,1})for(int kind=DEMAND;kind<LIMIT;kind++)if(kind!=ONLYFILL&&kind!=ONLYSTORE)p.run(argv[2],2,gated,kind);
}
