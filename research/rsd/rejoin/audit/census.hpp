#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
#include <array>
#include <cassert>
#include <utility>
namespace younger {
template<class T> static unsigned bits(const T& v,unsigned i,unsigned n){
    uint64_t x=v[i/32];
    if(i%32+n>32)x|=uint64_t(v[i/32+1])<<32;
    return (x>>(i%32))&((1ULL<<n)-1);
}
struct Candidate { unsigned gap,pc,word,lead,port; };
struct Slot {
    unsigned born,pc,word,tag,ex,port,wb,wbvalue,op,miss,redirect,cause,killed;
    bool ordinary;
    std::vector<Candidate> found;
};
static Slot live[128];
static unsigned covered,retired,branch_count,selected,cut_owners,valid_alu,ret_alu,skipped;
static bool youngerThan(unsigned s,unsigned cut){return s!=cut && ((s-cut)&127)<64;}
static void observe(VTop_Core *c,unsigned n){
    const bool redir=c->branch[0]&1;
    const unsigned cut=bits(c->branch,21,7),cause=bits(c->branch,71,3);
    // Registered ALU outputs, including any observed together with a cut.
    for(unsigned i=0;i<3;i++){
        const auto f=c->flagUOps[i];
        if((f&3)!=1)continue;
        const unsigned s=(f>>6)&127;
        auto &x=live[s];
        if(!x.ordinary)continue;
        const auto r=c->resultUOps[i];
        assert(((f>>2)&15)==unsigned(i<2&&x.op>=8));
        assert(x.born && !x.wb && x.ex+1==cycles && x.port==i);
        assert((r&3)==1 && (f>>13)==x.tag && ((r>>2)&127)==x.tag && x.tag<64);
        x.wb=cycles;x.wbvalue=r>>9;valid_alu++;
    }
    for(unsigned i=0;i<3;i++){
        auto &u=c->LD_uop[i];
        if(!(u[0]&1))continue;
        unsigned s=bits(u,26,7);
        if(redir&&youngerThan(s,cut))continue;
        auto &x=live[s];
        unsigned fu=bits(u,2,4),op=bits(u,40,6);
        if(x.ordinary){
            assert(fu==unsigned((x.word&127)==23));
            assert(x.born && !x.ex && x.tag==bits(u,33,7) && x.op==op && !bits(u,1,1));
            x.ex=cycles;x.port=i;
        }
        if(i<2 && fu==1 && op>=2 && op<=7){
            assert(x.born && !x.ex && x.pc+2==bits(u,87,32) && (x.word&127)==99);
            x.ex=cycles;x.miss=c->__PVT__branchProvs[i][0]&1;
        }
    }
    for(unsigned i=0;i<4 && n<at;i++){
        const auto m=c->comUOps[i];if(!(m&1)||c->mispredFlush)continue;
        const unsigned s=(m>>4)&127;auto &x=live[s];auto &q=events[n];
        assert(x.born && q.pc==x.pc && q.insn==x.word && x.tag==((m>>11)&127));
        if(x.ordinary){if(!x.wb||x.wbvalue!=q.value) std::fprintf(stderr,"cycle %u sq=%u rn=%u ex=%u port=%u wb=%u PC=%x word=%x observed=%x expected=%x op=%u tag=%u\n",cycles,s,x.born,x.ex,x.port,x.wb,x.pc,x.word,x.wbvalue,q.value,x.op,x.tag);assert(x.wb&&x.wbvalue==q.value);ret_alu++;}
        if(q.flags&1){
            assert(x.ex && bool(x.redirect)==bool(x.miss));
            branch_count++;
            if(x.redirect){
                covered++;
                printf("M %u %u %u %u %u %u %zu\n",n,x.pc,cycles,x.redirect,x.cause,x.killed,x.found.size());
                for(auto &a:x.found){
                    unsigned mask=0;
                    for(unsigned j=1;j<=32 && n+j<events.size();j++){
                        auto &next=events[n+j];
                        if(next.pc==a.pc){assert(a.word==next.insn);mask|=1u<<(j-1);}
                    }
                    printf("A %u %u %u %u %u %u\n",a.gap,a.pc,a.word,a.lead,a.port,mask);
                }
            }
        }
        x={};n++;retired++;
    }
    assert(n==at);
    if(redir){
        Slot *owner=nullptr;
        if(cause==1||cause==2){
            auto &x=live[cut];
            assert(x.born&&x.miss&&x.ex+1==cycles&&!x.redirect);
            x.redirect=cycles;x.cause=cause;owner=&x;selected++;
        }
        for(unsigned j=1;j<64;j++){
            auto &y=live[(cut+j)&127];
            if(!y.born)continue;
            if(y.redirect)cut_owners++;
            if(owner){
                owner->killed++;
                if(y.wb)owner->found.push_back({j,y.pc,y.word,cycles-y.wb,y.port});
            }
            y={};
        }
    }else for(unsigned i=0;i<4;i++){
        auto &r=c->RN_uop[i];
        if(!(r[0]&1))continue;
        const unsigned s=bits(r,53,7);auto &x=live[s];auto &pd=c->__PVT__tc_sq[s];
        assert(!x.born);
        x.born=cycles;x.pc=bits(pd,47,31)*2;x.word=bits(pd,78,32);
        x.tag=bits(r,46,7);x.op=bits(r,35,6);
        unsigned opcode=x.word&127;
        if((bits(r,9,4)==0 || (bits(r,9,4)==1 && x.op==0)) && bits(r,41,5)!=0 && x.tag<64 && x.op<=10){
            if((pd[0]&3)==1 && x.pc<65536 && !(x.pc&3) &&
                (opcode==19||opcode==51||opcode==55||opcode==23)){
                assert(((x.word>>7)&31)==bits(r,41,5));
                x.ordinary=true;
            }else skipped++;
        }
    }
}
static void finish(){
    assert(covered==wrong&&branch_count==cond&&retired==at&&!targetMiss);
    printf("AUD %u %u %u %u %u %u %u\n",selected,cut_owners,covered,valid_alu,ret_alu,skipped,branch_count);
}
}
