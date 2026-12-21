// Inject after the pinned predictor declares its arrays. No direction is returned to fetch.
#include <cassert>
#include <vector>
#include <cstdint>
#include <cstdio>
struct Probe {
    struct Write{int bank,row;bool core;};
    gentry prior[NHIST+1];
    uint64_t tick=0,latest_fetch=0;
    std::vector<Write> writes;
    static inline int bank(int i,int index){
        int b=(index>>LOGG)+(i<BORN?0:NBANKLOW);
        assert(b>=0&&b<NBANKLOW+NBANKHIGH);
        return b;
    }
    FILE *output=fopen("probe.bin","wb"),*changes=fopen("updates.bin","wb");
    void before(int *index){
        for(int i=1;i<=NHIST;i++)if(NOSKIP[i])prior[i]=gtable[i][index[i]];
    }
    void after(int *index){
        for(int i=1;i<=NHIST;i++)if(NOSKIP[i]){
            const auto &a=prior[i],&b=gtable[i][index[i]];
            if(a.ctr==b.ctr&&a.tag==b.tag)continue;
            int id=bank(i,index[i]),row=index[i]&1023;
            bool tag=a.tag!=b.tag,sign=(a.ctr<0)!=(b.ctr<0);
            bool weak=(abs(2*a.ctr+1)==1)!=(abs(2*b.ctr+1)==1);
            writes.push_back({id,row,tag||sign});
            uint32_t x[]={uint32_t(tick),uint32_t(id|(row<<5)|(tag<<15)|(sign<<16)|(weak<<17))};
            assert(fwrite(x,sizeof(x),1,changes)==1);
        }
    }
    void cycle(uint64_t t){
        assert(t>latest_fetch&&t>=tick);
        if(t!=tick)writes.clear();
        tick=t;
    }
    template<class P> void observe(P &p,uint64_t seq,uint8_t piece,uint64_t pc,uint64_t now,bool vote){
        latest_fetch=now;
        assert(now>=tick);
        uint32_t codes[2]{};
        auto redo=[&](){return p.predict_using_given_hist(seq,piece,pc,p.active_hist,true);};
        for(int mode=0;mode<2;mode++){
            int hazards=0,strongonly=0,same=0,collide=0;
            int hide[NHIST+1]{};
            gentry saved[NHIST+1];
            if(tick==now&&!writes.empty()){
                for(int i=1;i<=NHIST;i++)if(NOSKIP[i]){
                    int id=bank(i,p.GI[i]),row=p.GI[i]&1023;
                    bool bypass=false,full=false,blocked=false;
                    for(const auto &w:writes){
                        if(id!=w.bank||(mode&&((w.row^row)&3)))continue;
                        blocked=true;full|=w.core;bypass|=w.row==row;
                    }
                    if(!blocked)continue;
                    if(bypass){same++;continue;}
                    collide++;
                    if(gtable[i][p.GI[i]].tag!=p.GTAG[i])continue;
                    hide[i]=full?2:1;
                    saved[i]=gtable[i][p.GI[i]];
                    strongonly+=!full;hazards++;
                }
            }
            uint32_t code=uint32_t(vote)<<5 | hazards<<6 | strongonly<<12 | same<<18 | collide<<24;
            for(int rule=0;rule<5;rule++){
                if(hazards)for(int i=1;i<=NHIST;i++)if(hide[i]){
                    auto &r=gtable[i][p.GI[i]];
                    r=saved[i];
                    if(rule==0||hide[i]==2)r.tag=~0u;
                    else if(rule<4){
                        int strength=rule==1?3:rule==2?0:2;
                        r.ctr=r.ctr<0?-strength-1:strength;
                    }
                }
                bool dir=hazards?redo():vote;
                code|=uint32_t(dir)<<rule;
            }
            if(hazards){
                for(int i=1;i<=NHIST;i++)if(hide[i])gtable[i][p.GI[i]]=saved[i];
                assert(redo()==vote);
            }
            codes[mode]=code;
        }
        assert(fwrite(codes,sizeof(codes),1,output)==1);
    }
} tc_probe;
