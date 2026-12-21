#include "VTop.h"
// Observe the settled falling-edge state consumed by the next rising edge.
#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
#include "VTop_Rename__WC5.h"
#include "VTop_TagBuffer.h"
#include <cassert>
#include <unistd.h>
namespace recovery {
struct Counts {
    unsigned redirects=0,memory=0,ordering=0,conditional=0,replaced=0,replay=0,
        exposed=0,episodes=0,post=0,missing=0,stable=0,strict=0,all_four=0;
} ctr;
static bool last_flush=false,conditional=false,has_wait=false;
static unsigned candidates[4],saved[4][3],wanted=0;
static bool pending=false,all=false;
static void sample(VTop* dut) {
    auto* c=dut->Top->soc->core;
    auto* r=c->rn;
    auto* t=r->tb;
    const bool redirect=c->branch[0]&1, flush=c->mispredFlush;
    const int cause=(c->branch[2]>>7)&7;
    unsigned valid=0, need=0, absent=0, same=0;
    for (int i=0;i<4;i++) {
        if(c->__Vcellinp__rn__IN_uop[i][0]&1) {
            valid|=1u<<i;
            if (r->__PVT__TB_tagNeeded[i]) {
                need|=1u<<i;
                if(!t->__PVT__OUT_issueTagsValid[i]) absent|=1u<<i;
            }
        }
        if(t->__PVT__issueTagsValid[i] && candidates[i]==t->__PVT__issueTags[i] &&
           (t->free&(1ull<<t->__PVT__issueTags[i]))) same|=1u<<i;
    }
    bool port=r->__PVT__portStall, enabled=c->frontendEn;
    assert(bool(c->RN_stall)==(port||(flush&&valid)||(enabled&&absent)));
    bool ready=enabled&&valid&&!port&&!redirect;
    if(pending) {
        pending=false;
        if(ready && !c->RN_stall && !flush) {
            assert(wanted==need);
            for(int i=0;i<4;i++) {
                for(int j=0;j<3;j++)assert(saved[i][j]==c->__Vcellinp__rn__IN_uop[i][j]);
                if(need&(1u<<i))assert(t->__PVT__OUT_issueTagsValid[i] &&
                        t->__PVT__OUT_issueTags[i]==candidates[i] && r->__PVT__RAT_issueValid[i]);
            }
            ctr.strict++;
            ctr.all_four+=all;
        }
    }
    if(redirect){
        assert(cause<6);
        ctr.redirects++;
        ctr.memory+=cause==5;
        ctr.ordering+=cause==0;
        ctr.replaced+=conditional;
        conditional=cause==1 || cause==2;
        has_wait=false;
        ctr.conditional+=conditional;
    } else if(conditional && flush) {
        ctr.replay++;
        if(ready) {
            ctr.exposed++;
            ctr.episodes+=!has_wait;
            has_wait=true;
        }
    } else if(conditional) {
        if(last_flush && ready) {
            ctr.post++;
            if(absent) {
                ctr.missing++;
                if((need&same)==need) {
                    ctr.stable++;
                    pending=true;
                    all=(same==15);
                    wanted=need;
                    for(int i=0;i<4;i++)for(int j=0;j<3;j++)
                        saved[i][j]=c->__Vcellinp__rn__IN_uop[i][j];
                }
            }
        }
        conditional=false;
    }
    if(flush)for(int i=0;i<4;i++)candidates[i]=t->__PVT__issueTagsValid[i]?t->__PVT__issueTags[i]:64;
    last_flush=flush;
}
static void finish(unsigned redirects,unsigned memory,unsigned ordering) {
    assert(ctr.redirects==redirects && ctr.memory==memory && ctr.ordering==ordering);
    printf("RECOVERY %u %u %u %u %u %u %u %u %u %u %u %u %u\n",ctr.redirects,ctr.memory,
       ctr.ordering,ctr.conditional,ctr.replaced,ctr.replay,ctr.exposed,ctr.episodes,
       ctr.post,ctr.missing,ctr.stable,ctr.strict,ctr.all_four);
}
}
