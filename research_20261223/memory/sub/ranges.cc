#define SCORE_ONLY
#include "watch.hh"
#include <fstream>
#include <map>
#include <string>
#include <iostream>
using namespace watch;
using namespace std;
int main(int argc,char**argv){
   assert(argc==3);
   auto v=watch::ranges();assert(!v.empty());
   vector<Payload>data(v.size());Payload p;ifstream source(argv[1],ios::binary);
   while(source.read((char*)&p,sizeof(p)))data.at(p.id)=p;
   assert(source.eof());
   map<string,long long> sums;
   ifstream events(argv[2],ios::binary);Sample x;
   while(events.read((char*)&x,sizeof(x))){
      if(x.id>=1000000||x.source!=3||x.own)continue;
      auto&r=v.at(x.id);auto&s=v.at(x.leader);
      assert(r.bytes&&s.bytes&&(r.addr^s.addr)==x.delta&&x.leader!=x.id);
      assert(data.at(x.id).id==x.id&&data.at(x.leader).id==x.leader);
      U low=max(r.addr,s.addr),high=min(r.addr+r.bytes,s.addr+s.bytes);
      bool overlap=high>low,conflict=false;
      for(U a=low;a<high;a++)conflict|=data[x.id].bytes[a-r.addr]!=data[x.leader].bytes[a-s.addr];
      bool clean=r.version==s.version;
      bool global=r.stores==s.stores;
      bool before=x.start&&x.start<x.match&&x.issue+2<=x.match;
      bool prereq=(x.snap&1)&&x.issue+2<=x.match;
      sums["seen"]++;
      sums["split"]+=!r.valid()||!s.valid();
      sums["older"]+=x.id>x.leader;
      sums["range"]+=s.includes(r);
      sums["word"]+=s.same(r,8);
      sums["s16"]+=s.same(r,16);
      sums["s32"]+=s.same(r,32);
      sums["nonoverlap"]+=!overlap;
      sums["observedDifferent"]+=conflict;
      sums["differentSameVersion"]+=conflict&&clean;
      sums["differentNoStore"]+=conflict&&global;
      sums["differentSubset"]+=conflict&&s.includes(r);
      sums["sameLineEpoch"]+=clean;
      sums["sameStoreEpoch"]+=global;
      sums["preStart"]+=prereq;
      sums["prevCycle"]+=before;
      sums["sectorFeasible"]+=prereq&&s.same(r,16)&&global;
      sums["sectorLine"]+=prereq&&s.same(r,16)&&clean;
      sums["wordFeasible"]+=prereq&&s.same(r,8)&&global;
      sums["subsetFeasible"]+=prereq&&s.includes(r)&&global;
   }
   assert(events.eof());
   for(auto&[k,v]:sums)cout<<k<<" "<<v<<"\n";
}
