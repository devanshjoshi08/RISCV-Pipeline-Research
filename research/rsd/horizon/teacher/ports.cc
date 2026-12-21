// Independent vector timeline for two-tick teacher writes and optional repair.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <algorithm>
#include <tuple>
#include <vector>
using U=uint64_t;
struct Raw{U id,pc,tick,ex,slow,y;};
struct Op{U tick,id,key; int kind,slow,y;bool score;};
struct Replay{
    int state[8][2048]{};
    int agreeMiss[8]{},errors[8]{},repair[8]{};
    int lostSlow=0,lostFix=0;
    U previous=UINT64_MAX;
    void step(const Op &op,bool single){
        auto [tick,id,key,kind,slow,y,score]=op;
        if(kind>0){
            if(single&&previous==tick){
                if(score)(kind==1?lostSlow:lostFix)++;
                return;
            }
            previous=tick;
        }
        for(int mask=0;mask<8;mask++){
            int &x=state[mask][key]; // -1,0,1,2 with initial weak not taken
            if(!kind){
                if(score){agreeMiss[mask]+=(x>0)!=slow;errors[mask]+=(x>0)!=y;}
                continue;
            }
            int side=slow;
            if(kind==2){
                bool weak=x==0||x==1;
                bool correct=(x>0)==y;
                int bit=correct?(weak?4:0):(weak?1:2);
                if(!(mask&bit))continue;
                side=y;
                repair[mask]+=score;
            }
            x=std::clamp(x+(side?1:-1),-1,2);
        }
    }
};
int main(int argc,char** argv){
    assert(argc==2);
    U warm=strtoull(argv[1],nullptr,10);
    Raw e;
    std::vector<Op> ops;
    U n=0,h=0;
    while(fread(&e,sizeof e,1,stdin)){
        bool score=++n>warm;
        U k=(e.pc>>2)&2047;
        Op r{e.tick,e.id,k+2048*h,0,int(e.slow),int(e.y),score};
        ops.push_back(r);
        r.kind=1;r.tick=e.tick+2;ops.push_back(r);
        if(e.ex>=r.tick&&e.slow!=e.y){r.kind=2;r.tick=e.ex;ops.push_back(r);}
        h=((h<<1)+e.slow)&255;
    }
    assert(feof(stdin));
    std::sort(ops.begin(),ops.end(),[](auto&a,auto&b){
        return std::tie(a.tick,a.kind,a.id)<std::tie(b.tick,b.kind,b.id);
    });
    for(unsigned idx:{0,1}){
        Replay unit[2]{};
        for(auto op:ops){
            op.key=(op.key&2047)^((op.key>>11)*idx);
            unit[0].step(op,false);
            unit[1].step(op,true);
        }
        for(unsigned port:{0,1}){
            auto &r=unit[port];
            for(int mask=0;mask<8;mask++)printf("%u,%u,%d,%d,%d,%d,%d,%d\n",idx,port,mask,
                r.agreeMiss[mask],r.errors[mask],r.repair[mask],r.lostSlow,r.lostFix);
        }
    }
}
