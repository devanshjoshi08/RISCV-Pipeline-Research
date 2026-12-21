#include "VTop.h"
#include "verilated.h"
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <memory>
struct Event {uint32_t pc,insn,next,rd,value,flags;};
static_assert(sizeof(Event)==24);
static std::vector<Event> events;
static unsigned at=0, cycles=0, first=0, cond=0, wrong=0, targetMiss=0, redir=0, memory=0, trap=0, br=0;
static bool error=false;
struct Profile {unsigned count,actual,errors,targets;};
static Profile sites[16384];
extern "C" void tc_redirect(int b,int m,int t) { if(at<events.size()){++redir;br+=b;memory+=m;trap+=t;} }
extern "C" void tc_commit(int pc,int insn,int rd,int value,int taken,int target,int retired){
    if(error || at==events.size()) return;
    const Event &q=events[at];
    if (at==0) first=cycles;
    if (q.pc!=unsigned(pc) || q.insn!=unsigned(insn) || q.rd!=unsigned(rd) ||
        (q.rd && q.value!=unsigned(value)) || !retired) {
        std::fprintf(stderr,"Mismatch cycle %u n=%u PC %08x/%08x inst %08x/%08x rd %d/%u data %08x/%08x retire=%d\n",
            cycles,at,pc,q.pc,insn,q.insn,rd,q.rd,value,q.value,retired);
        error=true;return;
    }
    if(q.flags&1u){
        ++cond;
        if(unsigned(pc)>=65536 || pc%4)std::abort();
        Profile &site=sites[unsigned(pc)>>2];
        site.count++;
        site.actual+=bool(q.flags&2u);
        site.errors+=taken!=int(bool(q.flags&2u));
        site.targets+=taken && (q.flags&2u) && q.next!=unsigned(target);
        wrong+=(taken!=int(bool(q.flags&2u)));
        targetMiss+=taken && (q.flags&2u) && q.next!=unsigned(target);
    }
    ++at;
}
int main(int argc,char **argv) {
    if(argc<2 || sizeof(int)!=4)return 2;
    auto trace=std::fopen(argv[1],"rb"); if(!trace)return 3;
    Event q; while(std::fread(&q,1,sizeof(q),trace)==sizeof(q))events.push_back(q);
    if(!std::feof(trace) || std::ftell(trace)!=long(events.size()*sizeof(q)) || events.empty() || events.back().pc!=0x1004)return 4;
    std::fclose(trace);
    VerilatedContext ctx; ctx.threads(1);ctx.commandArgs(argc,argv);
    auto dut=std::make_unique<VTop>(&ctx);
    auto tick=[&](){dut->clk=1;dut->eval();ctx.timeInc(1);dut->clk=0;dut->eval();ctx.timeInc(1);};
    dut->en=0;dut->rst=1;dut->clk=0;dut->eval();tick();tick();
    dut->rst=0;dut->en=1;
    while(!ctx.gotFinish() && !error && at<events.size() && cycles<10000000 && !dut->OUT_halt){
        cycles++;tick();
    }
    dut->final();
    for(unsigned i=0;i<16384;i++)if(sites[i].count){
        const Profile &s=sites[i];
        std::printf("SITE %u %u %u %u %u\n",i*4,s.count,s.actual,s.errors,s.targets);
    }
    std::printf("OBS cycles=%u first=%u retired=%u count=%zu cond=%u errors=%u targets=%u redirects=%u memory=%u ordering=%u branch=%u\n",
       cycles,first,at,events.size(),cond,wrong,targetMiss,redir,memory,trap,br);
    return (error || at!=events.size())?1:0;
}
