#define SCORE_ONLY
#include "watch.hh"
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
using namespace std;
using namespace watch;
map<string,long long> score;
vector<Sample> read(const char* path){
   ifstream f(path,ios::binary);assert(f);Sample x;
   vector<Sample> r(1000000);
   while(f.read((char*)&x,sizeof(x))){
       if(x.id>=r.size())continue;
       assert(x.issue&&!r[x.id].issue&&x.deliver&&x.done>x.deliver&&x.match>=x.issue+1);
       assert(!(x.snap&2)||(x.snap&1));
       if(x.source==3&&x.own)assert(x.match>=x.issue+3&&x.start+3<=x.match);
       r[x.id]=x;
   }
   assert(f.eof());return r;
}
int main(int argc,char**argv){
   assert(argc==3);auto anchor=read(argv[1]),test=read(argv[2]);
   auto &u=score;bool detail=std::getenv("DETAIL");
   for(unsigned i=1;i<test.size();i++){
      auto& b=anchor[i];auto& x=test[i];
      if(!x.issue)continue;
      u["issued"]++;u["matched"]+=x.own;
      int dt=x.deliver-x.issue;
      u["age"]+=dt;u["age1"]+=dt==1;u["age2"]+=dt==2;u["age3"]+=dt==3;
      u["hits"]+=x.source==3;u["fills"]+=x.source==4;u["other"]+=x.source>4;
      u["use"]+=x.use>0;u["useload"]+=x.kind==1;u["fastuse"]+=x.use==x.done;
      u["unstarted"]+=!(x.snap&1);u["unchecked"]+=!(x.snap&2);
      u["dlag"]+=x.deliver-x.match;
      for(int kind=3;kind<=5;kind++){
         string s=kind==3?"h":kind==4?"f":"w";
         bool y=!x.own&&x.source==kind;
         u[s+"x"]+=y;u[s+"unstarted"]+=y&&!(x.snap&1);u[s+"unchecked"]+=y&&!(x.snap&2);
         u[s+"generated"]+=y&&bool(x.snap&4);u[s+"short"]+=y&&dt<3;
         u[s+"use"]+=y&&x.use>0;u[s+"fast"]+=y&&x.use==x.done;
         u[s+"load"]+=y&&x.kind==1;u[s+"fastload"]+=y&&x.use==x.done&&x.kind==1;
         u[s+"byte"]+=y&&!x.delta;u[s+"word"]+=y&&x.delta<8;
      }
      if(detail){
         bool y=!x.own&&x.source==3;
         u["hrMissing"]+=y&&!x.receipt;
         u["hrSame"]+=y&&x.receipt==x.deliver;
         u["hrEarlier"]+=y&&x.receipt&&x.receipt>x.deliver;
         u["hrBeforeStart"]+=y&&x.start>x.deliver;
         u["hrSameStart"]+=y&&x.start==x.deliver;
         u["hrBeforeTag"]+=y&&x.lookup>x.deliver;
         u["hrBeforeProduce"]+=y&&x.respond>x.deliver;
         u["hrChildEarly"]+=y&&x.use&&x.receipt>x.use;
         u["hrChildNoTag"]+=y&&x.use&&x.lookup>x.use;
         u["hrChildNoResp"]+=y&&x.use&&x.respond>x.use;
         u["hrLoadEarly"]+=y&&x.kind==1&&x.receipt>x.use;
         u["hrOwnFill"]+=y&&x.origin==4;
         u["hrOwnWQ"]+=y&&x.origin==5;
         u["hrOwnHit"]+=y&&x.origin==3;
         u["hrNoIssue"]+=y&&!x.start;
         u["wqConfirmed"]+=x.channel;
         u["wqCross"]+=x.source==5&&!x.own&&x.delta>=8;
         u["wqNoProbe"]+=x.source==5&&!x.own&&!x.lookup;
      }
      if(std::getenv("ACTUAL")){
         bool y=!x.own&&x.source==3;
         u["hrLeaderOlder"]+=y&&x.leader<i;
         u["hrLeaderYounger"]+=y&&x.leader>i;
         u["hrAccepted"]+=y&&bool(x.accept);
         u["hrBeforeAccept"]+=y&&x.accept>x.deliver;
         u["hrChildBeforeAccept"]+=y&&x.use&&x.accept>x.use;
         u["hrLaterRetry"]+=y&&x.lookup&&x.lookup<x.accept;
         u["hrUninitiated"]+=y&&x.start>=x.deliver;
         u["hrCrReadyChild"]+=y&&x.use&&x.use<x.receipt&&x.use==x.done;
         u["hrStrict"]+=y&&x.receipt>x.deliver&&x.start>=x.deliver;
         u["hrShortWord"]+=y&&x.delta<8&&x.receipt>x.deliver&&dt<3;
         u["hrEarlyCross"]+=y&&x.delta>=8&&x.receipt>x.deliver&&dt<3;
      }
      bool pair=x.issue&&b.issue,focus=pair&&b.source==3&&!b.own;
      bool same=focus&&b.child&&b.child==x.child;
      u["common"]+=pair;u["focus"]+=focus;u["useCommon"]+=same;
      auto lag=[](T a,T t){return a?int(a-t):0;};
      int l=lag(x.deliver,x.issue)-lag(b.deliver,b.issue);
      int use=lag(x.use,x.issue)-lag(b.use,b.issue);
      u["delta"]+=focus*l;u["positive"]+=focus&&l>0;u["negative"]+=focus&&l<0;
      u["usedelta"]+=same*use;u["plususe"]+=same&&use>0;u["minususe"]+=same&&use<0;
      bool load=same&&b.kind==1;
      u["loadsame"]+=load;u["loaddelta"]+=load*use;
      bool lfast=load&&b.use==b.done;
      u["lf"]+=lfast;u["lfdelta"]+=lfast*use;
      bool shortHit=lfast&&lag(b.deliver,b.issue)<3;
      u["lfs"]+=shortHit;u["lfsdelta"]+=shortHit*use;
   }
   for(auto&[k,v]:u)cout<<k<<" "<<v<<"\n";
}
