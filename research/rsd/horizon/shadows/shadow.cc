// Fixed correct-path data graph. Each replacement is isolated, never propagated.
#include <array>
#include <cassert>
#include <cstdio>
#include <algorithm>
#include <vector>
#include <cstdint>
using U=uint32_t;
struct Event {U pc,op,next,rd,value,flags;};
struct Counts {U seen=0,regular=0,eligible=0,taken=0,late=0,newsrc=0,oldrd=0,early=0,use=0,killed=0,end=0,cycles=0;};
struct Candidate {U pc,all,need;};
struct Inputs {U a=0,b=0;};
static U code(U op){return op&127;}
static Inputs sources(U op){
    const U x=(op>>15)&31,y=(op>>20)&31;
    switch(code(op)){
    case 19:case 3:case 103:return {x,0};
    case 35:case 51:case 99:return {x,y};
    case 55:case 23:case 111:case 15:return {};
    case 115:return {(op&(1<<14))?0U:x,0};
    default:assert(false);return {};
    }
}
static U latency(U x,U l){return code(x)==3?l:code(x)==51&&(x>>25)==1?8u:1u;}
static int bdisp(U w){return int((w>>7&1)*2048+(w>>8&15)*2+(w>>25&63)*32)-int((w>>31)*4096);}
int main(){
    U rom[16384];assert(fread(rom,4,16384,stdin)==16384);
    std::vector<Event> program;
    Event e;
    while(fread(&e,sizeof e,1,stdin))program.push_back(e);
    assert(feof(stdin)&&!program.empty());
    for(U load:{3u,8u}){
        std::array<U,32> ready{};
        std::array<std::vector<Candidate>,32> pending;
        std::vector<Counts> by(16384);
        Candidate arm{};U delayed=0;
        for(U j=0;j<program.size();j++){
            auto t=program[j];
            assert(t.pc<65536&&t.pc%4==0&&rom[t.pc/4]==t.op&&t.rd<32);
            if(j)assert(program[j-1].next==t.pc);
            Inputs r=sources(t.op);
            U start=j/4,issue=std::max({start,ready[r.a],ready[r.b]});
            // Retire the first architectural consumer of each tested shadow.
            for(U reg:{r.a,r.b}){
                if(!reg||pending[reg].empty())continue;
                U other=std::max({start,reg==r.a?0:ready[r.a],reg==r.b?0:ready[r.b]});
                for(auto c:pending[reg]){
                    auto& z=by[c.pc/4];
                    z.use++;
                    U slack=std::max(c.all,other)-std::max(c.need,other);
                    z.early+=slack!=0;z.cycles+=slack;
                }
                pending[reg].clear();
            }
            if(t.rd){
                for(auto c:pending[t.rd])by[c.pc/4].killed++;
                pending[t.rd].clear();
                ready[t.rd]=issue+latency(t.op,load);
            }
            if(delayed){
                assert(t.pc==arm.pc+4&&t.rd==delayed);
                pending[delayed].push_back(arm);
                delayed=0;
            }
            if(code(t.op)!=99||bdisp(t.op)!=8)continue;
            auto& c=by[t.pc/4];c.seen++;
            U word=rom[t.pc/4+1],rd=word>>7&31,op=code(word);
            if(op!=19&&op!=51&&op!=55&&op!=23)continue;
            c.regular++;
            if(!rd||latency(word,load)>1)continue;
            auto src=sources(word);
            if(src.a&&src.b&&src.a!=src.b&&src.a!=rd&&src.b!=rd)continue;
            bool skip=t.flags&2;
            assert(t.next==t.pc+(skip?8:4));
            c.eligible++;c.taken+=skip;
            U opready=std::max(ready[src.a],ready[src.b]);
            U pred=issue+1;
            // The conditional op cannot dispatch before the nominal following slot.
            U base=std::max(pred,(j+1)/4);
            U all=std::max({base,opready,ready[rd]})+1;
            U need=std::max(base,skip?ready[rd]:opready)+1;
            assert(all>=need);
            if(all>need){c.late++;c.newsrc+=skip;c.oldrd+=!skip;}
            arm=Candidate{t.pc,all,need};
            if(skip)pending[rd].push_back(arm);
            else delayed=rd;
        }
        for(auto& v:pending)for(auto c:v)by[c.pc/4].end++;
        assert(!delayed);
        for(U i=0;i<by.size();i++)if(by[i].seen){
            auto &c=by[i];
            assert(c.eligible==c.use+c.killed+c.end&&c.late==c.newsrc+c.oldrd&&c.early<=c.late);
            printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",load,4*i,c.seen,c.regular,c.eligible,c.taken,c.late,c.newsrc,c.oldrd,c.early,c.use,c.killed,c.end,c.cycles);
        }
    }
}
