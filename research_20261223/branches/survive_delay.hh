#pragma once
#include <array>
#include <unordered_set>
#include <unordered_map>
#include <algorithm>
#include <deque>
#include <cstdlib>
#include <cassert>
#include <cstdint>
#include <cstdio>
namespace delta_age {
// The scratch observer maintains a reference feature at fetch solely to charge
// false redirects from the outset. An independent queue admits positive gains
// only on program-ordered demand issue. Both must agree for every completed key.
using U=uint64_t;
constexpr U hitpc=0x1d92c8ea, feeder=0x1d92c8e6;
static unsigned env(const char*s,unsigned d){auto v=std::getenv(s);return v?std::atoi(v):d;}
constexpr unsigned inf=0xffffffffU;
struct Filter{
    std::unordered_set<U> exact;
    std::array<std::array<unsigned,4>,64> tag{};
    static U mix(U x){
      x^=x>>19;x^=x>>9;x^=x>>37;return x;
    }
    bool insert(U address,unsigned mode){
       switch(mode){
        case 0:return false;
        case 1:return exact.insert(address).second;
        case 2:case 3:case 4:case 5:break;
        case 6:return true;
        default:std::abort();
       }
       auto h=mix(mode==3?address>>6:address);
       unsigned sets=mode==4?16:64;
       auto& row=tag[(h>>4)&(sets-1)];
       unsigned t=1+((h^(h>>12)^(h>>23)^(h>>36))&4095);
       int a=0;while(a<4&&row[a]!=t)++a;
       for(int i=std::min(a,3);i;i--)row[i]=row[i-1];row[0]=t;
       return mode==5?a<4:a==4;
    }
};
struct Offer{
    U seq=0,addr=0;bool alert=false,selected=false;
    unsigned issued=inf,granted=inf;
};
struct Observer{
    Filter pessimistic,online;
    unsigned mode=env("SV_MODE",0),delay=env("SV_DELAY",4),last=0;
    std::unordered_map<U,Offer> rows;
    std::deque<U> heads;
    unsigned all=0,ordered=0,forward=0,right=0,wrong=0,early=0,late=0,peak=0;
    unsigned long cost=0,ordercost=0;
    void fetch(U n,U address){
       auto&r=rows[n];assert(!r.seq);
       r.seq=n;r.addr=address;r.alert=pessimistic.insert(address,mode);
       heads.push_back(n);all++;peak=std::max(peak,unsigned(heads.size()));
    }
    bool charge(U n,bool y,bool base,bool eligible){
       auto it=rows.find(n-1);assert(it!=rows.end());auto&r=it->second;
       if(eligible&&base&&r.alert){
          r.selected=true;
          // mode6 is a site oracle. Other modes conservatively interrupt every
          // originally correct taken forecast selected by this address rule.
          if(mode==6&&y){r.selected=false;return false;}
          right+=!y;wrong+=y;
          return y;
       }
       return false;
    }
    void issue(U n,U addr,unsigned t,bool done){
       auto&r=rows.at(n);assert(r.addr==addr);
       if(r.issued!=inf){assert(done);return;}
       r.issued=t;forward+=done;
       while(!heads.empty()){
          auto&x=rows.at(heads.front());if(x.issued==inf)break;
          auto v=online.insert(x.addr,mode);assert(v==x.alert);
          // One 4-way tag lookup and update per cycle. Start only once prior
          // same-feeder demands have appeared in the issue stream.
          last=std::max(t,last+1);x.granted=last+delay;
          ordercost+=last-x.issued;ordered++;heads.pop_front();
       }
    }
    bool grant(U n,unsigned now){
       auto pos=rows.find(n-1);
       return pos!=rows.end()&&pos->second.selected&&pos->second.granted<=now;
    }
    void account(U n,unsigned now,bool taken){
       auto&r=rows.at(n-1);
       if(r.selected&&!taken){
          if(r.granted<now)cost+=now-r.granted;else ++late;
       }
    }
    ~Observer(){
       auto out=std::fopen(std::getenv("SV_STATS"),"w");assert(out);
       std::fprintf(out,"%u,%u,%u,%u,%u,%u,%u,%u,%lu,%lu\n",
         all,ordered,forward,right,wrong,early,late,peak,cost,ordercost);
       std::fclose(out);
    }
};
static Observer train;
}
