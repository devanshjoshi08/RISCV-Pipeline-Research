// Passive falling-edge monitor. Only PC and instruction bytes are candidates.
#include "VTop_Top.h"
#include "VTop_SoC.h"
#include "VTop_Core.h"
#include <cassert>
#include <array>
namespace fetchcheck {
using U=uint32_t;
template<class T> U field(const T& v,U lo,U n){
 uint64_t x=v[lo/32];
 if(lo%32+n>32)x|=uint64_t(v[lo/32+1])<<32;
 return (x>>(lo%32))&((1ULL<<n)-1);
}
struct Word {
 U birth,serial,pc,ins,id,valid;
 U exec,miss,chosen;
};
struct Redirect {
 U when,pc,dest,taken,competing,ordinal;
 std::vector<Word> killed;
};
static Word live[128];
static U tail=0,lastConflicts=0,lastSQ=0,seen=0,simultaneous=0;
static std::vector<Redirect> entries(1);
static std::vector<U> born;
static std::vector<uint8_t> flags(1);
static bool straight(U w){
 switch(w&127){
 case 3:case 35:case 19:case 23:case 51:case 55:return true;
 default:return false;
 }
}
static bool matches(const Word& q,const Event &e){return q.valid&&q.pc==e.pc&&q.ins==e.insn;}
static bool younger(U s,U cut){U gap=(s-cut)&127;return gap&&gap<64;}
static void observe(VTop_Core *c,U prior){
 bool redirect=c->branch[0]&1u;
 U cut=field(c->branch,21,7),cause=field(c->branch,71,3);
 bool open=!redirect&&c->frontendEn&&!c->RN_stall&&!c->mispredFlush;
 flags.push_back(U(redirect)+2*open+4*c->mispredFlush);
 for(U i=0;i<4&&prior<at;i++){
    auto m=c->comUOps[i];if(!(m&1)||c->mispredFlush)continue;
    U s=m>>4&127;
    Word &w=live[s];auto &e=events[prior];
    assert(w.birth&&matches(w,e));
    assert(!prior||s==((lastSQ+1)&127));lastSQ=s;
    if((e.insn&127)==99){
       assert(w.exec&&bool(w.chosen)==bool(w.miss));
       if(w.chosen){
          auto &r=entries[w.chosen];
          assert(r.pc==e.pc&&r.dest==e.next&&r.taken==bool(e.flags&2)&&!r.ordinal);
          r.ordinal=prior+1;seen++;
       }
    }
    born.push_back(w.birth);w={};prior++;
 }
 assert(prior==at);
 for(U i=0;i<2;i++){
    auto &u=c->LD_uop[i];
    if((u[0]&61)==5&&field(u,40,6)>=2&&field(u,40,6)<=7){
       U s=field(u,26,7);
       if(redirect&&younger(s,cut))continue;
       Word &w=live[s];assert(w.birth&&!w.exec&&w.pc+2==field(u,87,32));
       w.exec=cycles;w.miss=c->__PVT__branchProvs[i][0]&1;
    }
 }
 if(redirect){
    bool condCut=cause==1||cause==2;
    if(condCut){
       Word &w=live[cut];assert(w.birth&&w.miss&&w.exec+1==cycles&&!w.chosen);
       assert(field(c->branch,69,2)==0&&lastConflicts);
       w.chosen=entries.size();
       entries.push_back({cycles,w.pc,field(c->branch,28,32),U(cause==1),lastConflicts>1,0,{}});
    }
    for(U j=1;j<64;j++){
        auto &dead=live[(cut+j)&127];
        if(condCut&&dead.birth){
            Word temp=dead;temp.serial=tail-dead.serial;
            entries.back().killed.push_back(temp);
        }
        dead={};
    }
 }else for(U i=0;i<4;i++){
    auto &r=c->RN_uop[i];if(!(r[0]&1))continue;
    U s=field(r,53,7);
    auto &pd=c->__PVT__tc_sq[s];auto &w=live[s];
    assert(!w.birth);
    U pc=2*field(pd,47,31),ins=field(pd,78,32),id=field(pd,4,5);
    bool valid=field(pd,0,4)==1 && pc%4==0 && pc<65536 && id==field(r,30,5)
               && field(r,27,3)==((pc/2+1)&7);
    w={cycles,++tail,pc,ins,id,U(valid),0,0,0};
 }
 lastConflicts=0;
 for(U i=0;i<4;i++)lastConflicts+=c->__PVT__branchProvs[i][0]&1;
 simultaneous+=lastConflicts>1;
}
static void finish(){
 assert(seen==wrong&&born.size()==events.size());
 FILE *f=fopen(getenv("REJOIN"),"w");assert(f);
 fprintf(f,"H %u %u %u %u %u %u\n",at,cycles,wrong,U(entries.size()-1),simultaneous,tail);
 for(auto &r:entries){
    if(!r.ordinal)continue;
    const U n=r.ordinal,b=r.when;
    assert(n<at&&events[n].pc==r.dest&&born[n]>b);
    U killed=r.killed.size(),valid=0,any=0,pair=0,buf=0,qualifies=0;
    std::array<bool,8> used{};
    U common=0;
    for(U j=0;j<killed;j++){
        const auto &a=r.killed[j];
        if(!a.valid)continue;
        valid++;
        for(U k=0;k<8&&n+k<at;k++)if(!used[k]&&matches(a,events[n+k])){
            used[k]=true;common++;break;
        }
        if(!matches(a,events[n]))continue;
        any=1;buf|=a.serial<8;
        if(j+1>=killed||n+1>=at)continue;
        const auto &z=r.killed[j+1];
        if(!matches(z,events[n+1])||z.pc!=a.pc+4)continue;
        pair=1;
        if(a.serial<8&&z.serial<8&&a.serial==z.serial+1&&a.id==z.id&&a.pc/16==z.pc/16
           &&straight(a.ins)&&straight(z.ins))qualifies=1;
    }
    U rn=born[n],other=0,run=0,early=0,replay=0;
    for(U t=b+1;t<=rn;t++){
       other|=flags[t]&1;
       replay+=bool(flags[t]&4);
       if(t>=b+2&&(flags[t]&2)&&++run==2)early=t+1;
    }
    U prev=flags[b-1]&1,next=flags[b+1]&1;
    fprintf(f,"%u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",
      n,r.pc,r.dest,b,r.taken,killed,valid,common,any,pair,buf,qualifies,
      rn-b,early?early-b:0,replay,r.competing,prev,other+2*next);
 }
 assert(!fclose(f));
}
}
