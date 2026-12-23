// MASCOT-like diagnostic. Follows Mose et al. HPCA25, §IV. Explicit hashes
// and pending-update handling are ours. This is not the authors' simulator.
#pragma once
#include "cbp.h"
struct History {
    // Rolling hash (word-size polynomial modulo 2^64) for 8 geometric prefixes.
    static constexpr int L=8;
    u64 h[L]{}, p[L]{}, ring[128]{}, n=0;
    static constexpr u64 k=0x9e3779b97f4a7c15ULL;
    History(){p[0]=k; for (int j=1;j<L;j++)p[j]=p[j-1]*p[j-1];}
    void push(u64 x) {
        x=mix(x+17);
        for(int j=1;j<L;j++)
            h[j]=h[j]*k + x - ring[(n-(1<<j))&127]*p[j];
        ring[n++&127]=x;
    }
    void process(const Inst& a) {
        if(a.type==3)push(a.taken);
        if(a.indirect())push(2+(mix(a.target>>2)&31));
    }
};
struct MDP {
    struct Entry {
        u32 tag=0;
        u8 dist=0, use=0, bypass=0;
        bool valid=false;
    };
    using Set=std::array<Entry,4>;
    Set t[8][128]{};
    struct Pred {
        u32 key[8]{};
        int tab=-1, dist=0, use=0, bypass=0;
        bool smb() const {return dist && bypass==3 && use==7;}
    };
    static Entry* find(Set& set,u32 key) {
        for (auto &e:set) if(e.valid && e.tag==(key>>7)) return &e;
        return nullptr;
    }
    Pred read(u64 pc, const History& history) {
        Pred p;
        for(int i=0;i<8;i++) {
            u32 key=u32(mix(pc ^ history.h[i])) & ((1U<<23)-1);
            p.key[i]=key;
            auto* e=find(t[i][key&127],key);
            if(e) {p.tab=i; p.dist=e->dist; p.use=e->use; p.bypass=e->bypass;}
        }
        return p;
    }
    void update(const Pred& p,int reached,bool bypassable) {
        require(reached>=0 && reached<=127,"target too far");
        // Re-search on feedback to merge concurrent training of a context.
        for(int i=7;i>=0;i--) {
            u32 key=p.key[i];
            Entry* e=find(t[i][key&127],key);
            if(!e) continue;
            bool good=e->dist==reached;
            if(good) e->use=min(7,int(e->use)+1);
            else if (e->use) e->use--;
            e->bypass=(good && bypassable)? min(3,int(e->bypass)+1):0;
            if(good) return;
            alloc(p,i+1,reached,bypassable);
            return;
        }
        if(reached) alloc(p,0,reached,bypassable);
    }
    void alloc(const Pred& p,int start,int reached,bool bypassable) {
        for(int i=start;i<8;i++) {
            auto key=p.key[i]; auto &set=t[i][key&127];
            Entry *best=nullptr;
            for(auto &e:set) {
                if(!e.valid){best=&e;break;}
                if(!e.use && !best)best=&e;
            }
            if(best){*best={key>>7,u8(reached),u8(reached?6:2),u8(bypassable),true};return;}
            if(i==start)for(auto &e:set) e.use--;
        }
    }
};
