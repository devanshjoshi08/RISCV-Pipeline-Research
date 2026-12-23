// MASCOT geometry and *released* 23-bit folding equations, implemented as
// incremental cyclic XOR. The observation policy lives in the caller.
// Public source DOI 10.17863/CAM.114977, 2025 Mose et al., MIT.
#pragma once
#include "path_mdp.h"
struct Fold {
    static constexpr u32 mask23=(1U<<23)-1;
    static u32 roll(u32 x,unsigned n) {n%=23;return ((x<<n)|(x>>(23-n)))&mask23;}
    struct Event{u8 token=0,length=0;};
    Event ring[128]{};
    u32 counts[8]{},hash[8]{};
    unsigned n=0;
    void push(unsigned token,unsigned w) {
       require((w==1||w==5) && token<(1U<<w),"invalid history");
       for(int i=1;i<8;i++) {
          const Event &old=ring[(n-(1U<<i))&127];
          counts[i]+=w;counts[i]-=old.length;
          hash[i]=roll(hash[i],w)^token^roll(old.token,counts[i]);
       }
       ring[n++&127]={u8(token),u8(w)};
    }
    u32 key(u64 pc,int i) const {
        u32 h=i && n>(1U<<i)?hash[i]:0;
        u32 idx=u32(pc^(pc>>2)^(pc>>5)^h)&127;
        u32 tag=u32(pc^(pc>>3)^(pc>>7)^(h>>7))&65535;
        return idx|(tag<<7);
    }
};
struct CoarseMDP:MDP {
    Pred lookup(u64 pc,const Fold &path) {
        Pred p;
        for(int i=0;i<8;i++) {
            auto key=p.key[i]=path.key(pc,i);
            auto *e=find(t[i][key&127],key);
            if(e){p.tab=i;p.dist=e->dist;p.use=e->use;p.bypass=e->bypass;}
        }
        return p;
    }
    void write(const Pred& p,int actual,bool can,int active,bool train_absent,bool stall_only,bool stalled,bool failed) {
       int provider=-1;
       Entry* e=nullptr;
       for(int i=7;i>=0;i--) {
           auto key=p.key[i];e=find(t[i][key&127],key);
           if(e){provider=i;break;}
       }
       if(!train_absent && !actual && e && e->dist>active)return;
       if(stall_only && !failed && !stalled && (!e || e->dist!=actual)) return;
       if(e && e->dist==actual) {
          e->use=min(actual?7:3,int(e->use)+1);
          e->bypass=can?min(3,int(e->bypass)+1):0;
          return;
       }
       if(e) {
          if(e->use) e->use--;
          else {e->dist=actual;}
          e->bypass=0;
       }
       if(!actual && !e)return;
       for(int i=provider+1;i<8;i++) {
          auto key=p.key[i];auto &set=t[i][key&127];
          for(auto &slot:set) if(!slot.valid || !slot.use) {
             slot={key>>7,u8(actual),u8(actual?6:2),u8(can),true};return;
          }
          if(i<=provider+2)for(auto &slot:set)slot.use--;
       }
    }
};
