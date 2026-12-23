// Compact set of three largest distinct store IDs, including killed entries.
// Logical SSN for a live SQ slot is unique, in (floor,floor+N]. A branch
// may rewind the tail and reuse killed IDs. The release floor never rewinds.
// Hardware stores only modular ages and two touched-entry bitmaps. Caller
// supplies full monotone time for simulation; no historical SSNs in the table.
#pragma once
#include "cbp.h"
#include <array>
#include <bit>
using Rank=std::array<u64,3>;
template<unsigned N=128,unsigned extra=2,bool planes=true> struct Ranks {
    static_assert(N>=4&&N<=256&&std::has_single_bit(N));
    static_assert(extra>=1 && (!planes||extra>=2) && extra<=8);
    static constexpr unsigned bits=std::countr_zero(N),topmask=(N<<extra)-1;
    static constexpr unsigned row_bits=3*bits+extra;
    u32 packed[512]{};
    u64 touched[2][8]{};
    u64 floor=0;
    // Optional conservative uncertainty if an input update is skipped.
    // One age register per bank. Zero means no unretired skipped update.
    u64 poison[8]{};
    void release(u64 f) {
        require(f>=floor,"nonmonotonic release");
        if(f==floor)return;
        auto a=floor/N,b=f/N;
        if constexpr (planes) {
        if(b-a>=2) memset(touched,0,sizeof(touched));
        else if(b>a)memset(touched[b&1],0,sizeof(touched[0]));
        }
        floor=f;
        for(auto& p:poison)if(p<=floor)p=0;
    }
    static unsigned bucket(u64 ea){return unsigned((ea>>3)&511);}
    Rank read(unsigned k) const {
        if(planes&&!(((touched[0][k>>6]|touched[1][k>>6])>>(k&63))&1))return {};
        u32 p=packed[k];
        unsigned a=(p-u32(floor))&topmask;
        // Within last two release epochs, every stored tag was valid at
        // write time. Residue outside [1,N] can only be an expired tag.
        if(!a||a>N)return {};
        Rank y{floor+a,0,0};
        for(int j=1;j<=2;j++){
            unsigned d=(p-(p>>(j*bits+extra)))&(N-1);
            if(!d||d>=a)break; // upper marker or stale, all lower expired
            y[j]=y[0]-d;
        }
        return y;
    }
    void insert(unsigned k,u64 id){
        require(id>floor&&id<=floor+N,"insert outside SQ span");
        Rank x=read(k);
        u64 v=id;
        for(auto& a:x){
            if(a==v)break;
            if(a<v)std::swap(a,v);
        }
        u32 p=u32(x[0])&topmask;
        for(int j=1;j<=2;j++){
            u32 low=u32(x[j]?x[j]:x[0])&(N-1);
            p|=low<<(j*bits+extra);
        }
        packed[k]=p;
        if constexpr (planes)touched[(floor/N)&1][k>>6]|=1ULL<<(k&63);
    }
    void skip(unsigned k,u64 id){
        require(id>floor&&id<=floor+N,"drop outside SQ span");
        poison[k&7]=max(poison[k&7],id);
    }
};
struct TaggedStore {
    u64 id=0,ea=0;
    int width=0;
    bool overlaps(u64 lo,u64 hi) const {return ea<hi&&lo<ea+width;}
    bool covers(u64 lo,u64 hi) const {return ea<=lo&&ea+width>=hi;}
};
enum class Status { Empty, Forward, Partial, Overflow, Untracked };
struct Action {
    Status status;
    u64 id=0;
    int probes=0,depth=0;
    bool slow()const{return status!=Status::Forward&&status!=Status::Empty;}
};
template<unsigned N,unsigned extra,bool planes> Action lookup(const Ranks<N,extra,planes>& directory,const std::array<TaggedStore,N>& sq,
                                    u64 before,u64 lo,u64 hi,bool third=false){
    int count=0;
    unsigned k=directory.bucket(lo);
    auto untracked=directory.poison[k&7];
    auto ids=directory.read(k);
    for(int i=0;i<(third?3:2);i++){
        auto id=ids[i];
        if(!id||id>=before)continue;
        count++;
        const auto& s=sq[id&(N-1)];
        if(s.id!=id||!s.overlaps(lo,hi))continue;
        if(untracked>=id)return {Status::Untracked,0,count,i+1};
        if(!s.covers(lo,hi))return {Status::Partial,0,count,i+1};
        return {Status::Forward,id,count,i+1};
    }
    if(untracked)return {Status::Untracked,0,count};
    if(ids[2])return {Status::Overflow,0,count};
    return {Status::Empty,0,count};
}
