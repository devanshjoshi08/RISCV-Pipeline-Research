// Collision sketches for *ordered updates*. Physical storage is counted from
// the selected widths; this simulator uses expanded integers for assertions.
#pragma once
#include <cstdint>
#include <array>
#include <algorithm>
#include <bit>
#include <cassert>
#include "ledger.hpp"
namespace tiny {
using namespace ledger;
constexpr int G=13; // leave last logical history unmodified
constexpr U veto(int j){return U(1)<<slot[j] | ((slot[j]&1)?U(2)<<slot[j]:0);}
inline I fold(I x,int b){I v=0;for(int j=0;j<32;j+=b)v^=x>>j;return v&((1u<<b)-1);}
inline U hash_pc(U u){
    // Simple wiring. Fold 21-bit chunks; mix common PC region and middle bits.
    U t=u^(u>>21)^(u>>42)^(u>>63);
    t^=t>>11; t^=t>>6;return t;
}
struct Mode{
    const char*name;
    int rows,depth,width;
    bool prefix; // key by PC and shortest signature, not PC alone
    int admit=0; // 1 miss, 2 miss or weak, 3 admission gated and weak-only update
    bool same=false; // compare same label
    int first=0; // extra bits at first stored group, widen or narrow
    bool recycled=false; // keep last threshold instead of actual match
    int tag=12;
    int bits()const{
        int snapshots=2*depth;
        int counters=depth==1?2:depth==2?4:6;
        return rows*(snapshots*((G-int(prefix))*width+first)+tag+counters)+rows/2;
    }
};
inline const Mode cfg[]={
    {"base",0,0,0,false},
    {"pc2",128,2,2,false},
    {"key2",128,2,2,true},
    {"hot",128,2,2,true,1},
    {"weak",128,2,2,true,2},
    {"rare",128,2,2,true,3},
    {"key4",64,4,2,true},
    {"pc4",64,4,2,false},
    {"key1",256,1,2,true,0,false,0,false,10},
    {"key3",128,1,3,true},
    {"thin",128,4,1,true},
    {"pcwide",128,2,2,false,0,false,2},
    {"wide",128,2,2,true,0,false,3},
    {"tiny",64,2,2,true},
    {"same",128,2,2,true,0,true},
    {"recent",128,2,2,true,0,false,0,true},
    {"room",512,2,2,true},
    {"pcroom",512,2,2,false},
    {"pc1",256,1,2,false,0,false,0,false,10},
    {"pc3",128,1,3,false},
    {"same3",128,1,3,true,0,true},
    {"same1",256,1,2,true,0,true,0,false,10},
};
constexpr int N=sizeof(cfg)/sizeof(cfg[0]);
struct Site{
    I id=0;
    uint8_t valid[2]{};
    U codes[2][4]{};
    U previous=0;
};
struct Map {
    Mode m;
    int log=0;
    Site entry[512]{};
    unsigned char victim[256]{};
    long count=0,hits=0,trained=0,evict=0;
    explicit Map(int index):m(cfg[index]){
        if(index){assert(std::has_single_bit(unsigned(m.rows)));log=std::countr_zero(unsigned(m.rows/2));}
    }
    U code(const Event&e){
        U result=0;
        int shift=0;
        for(int j=int(m.prefix);j<G;j++){
            int w=m.width+(j==int(m.prefix)?m.first:0);
            // Interleave shifted bits of the tag and index. Different rotations
            // by length avoid using just one parity of adjacent folded histories.
            I z=e.keys[j];I l=z>>16,r=z&65535;
            U packed=fold(std::rotl<I>(l,((j*7+3)%16)+1)^std::rotl<I>(r,(j*5)%16),w);
            result|=packed<<shift;shift+=w;
        }
        assert(shift<=64);return result;
    }
    U access(const Event&e){
        ++count;
        if(!m.rows)return 0;
        U key=hash_pc(e.pc);
        if(m.prefix){
            // Lowest slot can only encode 6 direction bits and short path.
            // The signature includes physical-bank rotation, not just tag.
            U q=e.keys[0];
            key ^= (q>>2)^(q<<5)^(q>>13);
        }
        int set=key&((m.rows/2)-1);
        I id=(key>>log)&((1u<<m.tag)-1);
        int y=e.flags&1;
        bool wrong=y!=int((e.flags>>1)&1),weak=e.flags&8;
        if(m.admit==3&&!wrong&&!weak)return 0;
        int index=-1;
        for(int way=0;way<2;way++){
            auto &s=entry[2*set+way];
            if((s.valid[0]||s.valid[1])&&s.id==id){index=way;break;}
        }
        if(index<0){
            if(m.admit&&!wrong&&!(m.admit>=2&&weak))return 0;
            index=victim[set];auto &s=entry[2*set+index];
            evict+=s.valid[0]||s.valid[1];s={};s.id=id;
        }else ++hits;
        victim[set]=index^1;
        auto &s=entry[2*set+index];
        U z=code(e);int seek=m.same?y:!y;
        int best=-1;
        for(int k=0;k<s.valid[seek];k++){
            U diff=z^s.codes[seek][k];
            int matched=std::countr_zero(diff)-m.first;
            best=std::max(best,int(m.prefix)+std::max(0,matched)/m.width);
        }
        U banned=0;
        for(int j=0;j<std::min(G,best);j++)banned|=veto(j);
        for(int j=m.depth-1;j>=1;--j)s.codes[y][j]=s.codes[y][j-1];
        s.codes[y][0]=z;s.valid[y]=std::min(m.depth,s.valid[y]+1);trained++;
        if(m.recycled)std::swap(s.previous,banned);
        return banned;
    }
};
}
