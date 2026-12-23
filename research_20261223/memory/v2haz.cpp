// Byte-accurate aliases, approximate timing envelopes on ChampSim2 traces.
// No cycles saved are inferred from this program. All policies see one
// frozen schedule with perfect dependence handling, 5-cycle hit, optimistic
// 14-cycle miss and at most 192 loads and 114 stores in a 512-macro ROB.
// Sensitivity choices: all sources treated as address inputs versus the
// earliest nonzero GPR source. Neither is a measured address-ready time.
#include "v2reader.h"
#include "folded.h"
#include <deque>
#include <iostream>
#include <memory>
using namespace std;
struct Stat {
#define STATS(F) F(insn) F(ld) F(st) F(branch) F(rmw) F(sp) F(all_raw) F(raw) F(raw_sp) F(raw_rmw) F(raw_branch) F(cover) F(full) F(multi) F(different) F(piece) F(addr_haz) F(addr_haz_sp) F(addr_haz_rmw) F(addr_haz_branch) F(addr_haz_exact) F(addr_haz_nsp) F(al_gated) F(named) F(missed) F(named_wrong) F(ineffective) F(extra_wait) F(extra_cycles) F(smb_try) F(smb_wrong) F(smb_equal) F(smb_correct) F(smb_correct_plain) F(smb_no_store) F(smb_potential) F(smb_potential_plain) F(strict_risk) F(still_danger_sp) F(still_danger_rmw) F(still_danger_branch) F(still_danger_partial) F(still_danger_plain) F(unavailable_pred) F(negative) F(false_train) F(raw_solo) F(solo_danger) F(solo_miss)
#define D(x) long long x=0;
    STATS(D)
    static void header() {
        cout<<"trace,setup,policy";
#define H(x) cout<<"," #x;
        STATS(H)
        cout<<"\n";
    }
    void report(string name,int config,string policy)const {
        cout<<name<<","<<config<<","<<policy;
#define R(x) cout<<","<<x;
        STATS(R)
        cout<<endl;
    }
};
struct Store {
   u64 pc,ea;
   int size,commit,addr,data;
   bool stack,branch,rmw,solo;
   u8 val[64];
};
struct Feedback {
   int commit,dist,live;
   bool aligned,stalled,failed;
   MDP::Pred p;
};
struct Policy {
   CoarseMDP table;
   deque<Feedback> q;
   int which;
   Stat warm,total;
   explicit Policy(int arm):which(arm){}
};
struct ProgCache {
   struct Line{u64 tag=~0ULL;int last=-1;};
   Line lines[64][12]{};
   int latency(u64 ea,int n) {
      auto &set=lines[(ea>>6)&63];
      int v=0;
      for(int j=0;j<12;++j) {
         if(set[j].tag==(ea>>6)) {set[j].last=n;return 5;}
         if(set[j].last<set[v].last)v=j;
      }
      set[v]={ea>>6,n};return 14;
   }
};
constexpr int W=512,SQ=114,LQ=192,C=8,F=6;
struct Machine {
    int reg[256]{},commit[W]{},dispatch[F]{},lq[LQ]{},sn=0,ln=0,last_ret=0,last_dec=0,front=0;
    Store sq[SQ]{};
    ProgCache cache;
    Fold branches;
    int setup;
    u64 gh=0;
    unsigned char gshare[1<<16]{};
    vector<unique_ptr<Policy>> policies;
    explicit Machine(int opts,int arms):setup(opts) {
       for(int i=0;i<3;i++) if(arms&(1<<i))policies.push_back(make_unique<Policy>(i));
    }
    void step(int n,int skip,const V2&a,u64 nextpc) {
        require(!a.ld[1] && !a.sto[1] && a.features==3 && a.lsize[0]<=64 && a.ssize[0]<=64,"unsupported v2 shape");
        bool load=a.ld[0], store=a.sto[0];
        int dec=max({last_dec,dispatch[n%F]+1,commit[n%W]+1,front});
        if(load) dec=max(dec,lq[ln%LQ]+1);
        if(store)dec=max(dec,sq[sn%SQ].commit+1);
        last_dec=dispatch[n%F]=dec;
        int ready=dec+2,early=1<<29;
        int ndata=0;
        bool stack=false,has_dst=false;
        for(auto r:a.src)if(r && r!=26) {
           stack|=r==6;
           if((setup&2) && r==6 && (load||store))continue;
           ready=max(ready,reg[r]);
           if(r!=25) {early=min(early,reg[r]);ndata++;}
        }
        for(auto r:a.dst)has_dst|=r && r!=25 && r!=26 && r!=6;
        early=max(dec+2,ndata?early:dec+2);
        int store_ready=setup&1?early:ready;
        int done=ready+(a.type?3:1);
        if(load) {
           auto ea=a.ld[0];int width=a.lsize[0];
           bool plain=!a.br && !store && has_dst;
           u64 needed=width==64?~0ULL:((1ULL<<width)-1);
           int all_addr=0,all_data=0,parts=0,d=0,live=0;
           const Store* actual=nullptr;
           for(int k=1;k<=min(sn,SQ);++k) {
              auto &s=sq[(sn-k)%SQ];
              if(s.commit<dec)break;
              live++;
              if(!needed || s.ea>=ea+width || ea>=s.ea+s.size)continue;
              int lo=int(max(ea,s.ea)-ea),hi=int(min(ea+width,s.ea+s.size)-ea);
              u64 covered=(~0ULL<<lo)&(hi==64?~0ULL:((1ULL<<hi)-1));
              if(!(needed&covered))continue;
              needed&=~covered;parts++;
              all_addr=max(all_addr,s.addr);
              all_data=max(all_data,s.data);
              if(!d){actual=&s;d=k;}
           }
           bool dep=d;
           bool aligned=dep && actual->ea==ea && actual->size>=width;
           bool hazard=all_addr>ready;
           int lat=cache.latency(ea,n);
           done=max(max(ready,all_addr)+(needed?lat:4),all_data+2);
           int retire=max({last_ret,done+1,commit[(n+W-C)%W]+1});
           for(auto &ptr:policies) {
              auto &pol=*ptr;
              while(!pol.q.empty() && pol.q.front().commit<dec) {
                  auto &u=pol.q.front();
                  pol.table.write(u.p,u.dist,u.aligned,u.live,pol.which==0,pol.which==2,u.stalled,u.failed);
                  pol.q.pop_front();
              }
              auto p=pol.table.lookup(a.pc,branches);
              const Store* guessed=p.dist && p.dist<=live?&sq[(sn-p.dist)%SQ]:nullptr;
              int at=guessed?max(ready,guessed->addr):ready;
              bool missed=all_addr>at;
              bool smb=p.smb() && guessed;
              bool okay=smb && actual==guessed && aligned;
              bool same=smb && guessed->size>=width && !memcmp(guessed->val,a.lval[0],width);
              bool op=aligned && actual->data<done;
              bool bad=smb && !okay;
              pol.q.push_back({retire,d,live,aligned,at>ready,missed||bad,p});
              auto &s=n<=skip?pol.warm:pol.total;
              s.ld++;s.rmw+=store;s.sp+=stack;
              s.all_raw+=dep;
              s.raw+=dep && plain;s.raw_sp+=dep && stack;s.raw_rmw+=dep && store;s.raw_branch+=dep && a.br;
              s.cover+=aligned;s.full+=dep && !needed;
              s.multi+=parts>1;s.different+=dep && actual->ea!=ea;s.piece+=dep && (parts>1||needed);
              s.addr_haz+=hazard;s.addr_haz_sp+=hazard && stack;s.addr_haz_rmw+=hazard && store;
              s.addr_haz_branch+=hazard && a.br;s.addr_haz_exact+=hazard && aligned;
              s.addr_haz_nsp+=hazard && !stack && !actual->stack;
              s.al_gated+=hazard && !missed;
              s.named+=!!guessed;s.missed+=missed;s.named_wrong+=actual!=guessed;
              s.ineffective+=guessed && actual!=guessed && at==ready;
              s.extra_wait+=at>max(ready,all_addr);
              s.extra_cycles+=max(0,at-max(ready,all_addr));
              s.smb_try+=smb;s.smb_correct+=okay;s.smb_wrong+=bad;s.smb_equal+=bad&&same;
              s.smb_correct_plain+=okay && plain;s.smb_no_store+=smb && !actual;
              s.smb_potential+=op;s.smb_potential_plain+=op && plain;
              s.strict_risk+=missed && plain && !stack && !actual->stack && !actual->branch && !actual->rmw;
              s.still_danger_sp+=missed && stack;s.still_danger_rmw+=missed && store;
              s.still_danger_branch+=missed && a.br;s.still_danger_partial+=missed && (parts>1 || needed);
              s.still_danger_plain+=missed && plain;
              s.unavailable_pred+=p.dist>live;s.negative+=!actual && p.dist;
              s.false_train+=!actual && p.dist>live;
              s.raw_solo+=dep && actual->solo;s.solo_danger+=hazard && actual->solo;s.solo_miss+=missed && actual->solo;
           }
        }
        if(store)cache.latency(a.sto[0],n);
        if(a.br) {
           if(a.branch_type==2) {
              auto &c=gshare[(a.pc^gh)&65535];
              bool miss=(c>=2)!=a.taken;
              c=a.taken?min(int(c)+1,3):max(int(c)-1,0);
              gh=(gh<<1)|a.taken;
              if((setup&4) && miss)front=max(front,done+10);
              branches.push(a.taken,1);
           } else if(a.branch_type==1 || a.branch_type==4 || a.branch_type==5) {
              branches.push(nextpc&31,5);
           }
        }
        int retire=max({last_ret,done+1,commit[(n+W-C)%W]+1});
        commit[n%W]=last_ret=retire;
        if(load) lq[ln++%LQ]=retire;
        if(store) {
            auto& s=sq[sn++%SQ];
            s={a.pc,a.sto[0],a.ssize[0],retire,store_ready,load?done:ready,stack,bool(a.br),load,ndata<=1,{}};
            memcpy(s.val,a.sval[0],s.size);
        }
        for(auto d:a.dst) if(d && d!=26)reg[d]=done;
        for(auto &pol:policies)if(n>skip){pol->total.insn++;pol->total.st+=store;pol->total.branch+=a.br;}
    }
};
int main(int argc,char** argv)try{
    require(argc>=6,"v2haz SKIP END SETUP_MASK POLICIES name=file ..");
    Stat::header();
    int skip=stoi(argv[1]),end=stoi(argv[2]),setups=stoi(argv[3],nullptr,0),arms=stoi(argv[4],nullptr,0);
    for(int i=5;i<argc;i++) {
       string arg=argv[i];auto pos=arg.find('=');string name=arg.substr(0,pos);
       V2Reader r(arg.substr(pos+1));
       vector<unique_ptr<Machine>> sims;
       for(int k=0;k<8;k++) if(setups&(1<<k))sims.push_back(make_unique<Machine>(k,arms));
       V2 prev{};
       int n=r.scan(end+1,[&](int j,const V2 &a){
          if(j>1)for(auto &b:sims)b->step(j-1,skip,prev,a.pc);
          prev=a;
       });
       require(n==end+1,"short v2 window");
       for(auto &b:sims)for(auto &p:b->policies)
          p->total.report(name,b->setup,p->which==0?"all":p->which==1?"eligible":"stall");
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
