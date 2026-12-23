// Bounded, separate shadow correctors. Each consumes only pre-prediction
// fetch fields, delayed decoded fields or repaired history. Resolution feedback
// observed in a cycle is available to these tables on the next cycle.
#pragma once
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <cassert>
#include <cstdio>
namespace ht {
using u=uint64_t;
using h=uint16_t;
constexpr int N=7,entries=4096,depth=2048;
static int knob(const char* name){return std::getenv(name)?std::atoi(std::getenv(name)):0;}
static const int fix=knob("FIX_IMLI"),live=knob("LIVE");
struct Pred {u seq=0,pc=0; bool valid=false,base=false,hint=false; std::array<h,N> hist{};std::array<bool,N> flips{};};
struct Entry {h tag=0;int8_t c=0;bool valid=false;};
struct Pending {u x,seq;bool taken,back;};
struct Decode {u avail; bool extra;};
struct Count{u right=0,wrong=0;};
static std::array<std::array<Entry,entries>,N> tables;
static std::array<Pred,depth> inflight;
static std::array<h,1024> btb{};
static u nm=0,n=0,errors=0,sat=0,resets=0,site_n=0,site_m=0;
static std::array<Count,N> tally,site;
static std::deque<Pending> train;
static std::deque<Decode> pipe;
static h fp=0,mp=0,bits=0,decoded=0,direction=0,phase=0;
static h before_bits=0,before_mp=0,before_fp=0;
static u latest=0;
static bool hint(u pc) {return btb[(pc>>2)&1023]==h(0xc000|((pc>>12)&0x3fff));}
static void btb_update(u pc,bool back){btb[(pc>>2)&1023]=h(0x8000|(u(back)<<14)|((pc>>12)&0x3fff));}
static u hash(u pc,h hist,bool pred){
    // 12-bit index + 12-bit tag, alternate keys for the two base directions.
    u x=(pc>>2) ^ (pc>>26) ^ (pc>>50) ^ (pred?0x5bd1e9:0);
    return (x^hist^(u(hist)<<7)^(u(hist)>>5))&0xffffff;
}
static void apply(Pending p){
    auto& q=inflight[p.seq&(depth-1)];
    if(!q.valid||q.seq!=p.seq)std::abort();
    if(p.taken)btb_update(q.pc,p.back);
    for(int k=0;k<N;k++){
        u id=hash(q.pc,q.hist[k],q.base);
        auto &e=tables[k][id&(entries-1)];
        if(!e.valid||e.tag!=(id>>12))e={h(id>>12),0,true};
        e.c=std::clamp<int>(e.c+(q.base!=p.taken?1:-1),-4,3);
    }
    q.valid=false;
}
static void fetch(u seq,unsigned piece,u pc,u cycle){
    if(seq!=latest++)std::abort();
    while(!train.empty()&&train.front().x<cycle){apply(train.front());train.pop_front();}
    while(!pipe.empty()&&pipe.front().avail<=cycle){decoded=h((decoded<<1)|pipe.front().extra);pipe.pop_front();}
    before_bits=bits;before_mp=mp;before_fp=fp;
    bits=h((bits<<1)|(piece!=0));
    h pc4=h(((pc>>2)^(pc>>6)^(pc>>10))&15);
    fp=h((fp<<4)|pc4);
    if(piece==0){nm++;mp=h((mp<<4)|pc4);}
}
static void decode(u cycle,unsigned piece){pipe.push_back({cycle+2,piece!=0});}
static bool lookup(u seq,u pc,bool base){
    auto &q=inflight[seq&(depth-1)];
    if(q.valid)std::abort();
    q.valid=true;q.seq=seq;q.pc=pc;q.hint=hint(pc);q.base=base;
    q.hist={0,direction,before_mp,before_fp,before_bits,decoded,h(before_bits^(direction&0xff))};
    for(int k=0;k<N;k++){
        u id=hash(pc,q.hist[k],base);
        const auto &e=tables[k][id&(entries-1)];
        q.flips[k]=e.valid&&e.tag==(id>>12)&&e.c==3;
    }
    return base^(live>0&&q.flips[live-1]);
}
static bool target(u seq,bool actual,u imli){
    // Correct-path bookkeeping. CBP stops fetching immediately after a miss
    // and resumes after execution. This method never trains a table.
    auto &q=inflight[seq&(depth-1)];
    if(!q.valid||q.seq!=seq)std::abort();
    bool adjust=fix&&!actual&&q.hint;
    if(nm>400000){
        n++;errors+=q.base!=actual;sat+=imli==255;resets+=adjust;
        bool hot=q.pc==0xffffdfdf08b8ULL;
        if(hot){site_n++;site_m+=q.base!=actual;}
        for(int k=0;k<N;k++)if(q.flips[k]){
            if(q.base!=actual){tally[k].right++;if(hot)site[k].right++;}
            else{tally[k].wrong++;if(hot)site[k].wrong++;}
        }
    }
    direction=h((direction<<1)|actual);
    return adjust;
}
static void resolved(u seq,u pc,u cycle,bool taken,u target){
    train.push_back({cycle,seq,taken,target<pc});
}
static void report(){
    std::cout<<"HIST_AUDIT";
    for(auto x:{nm,latest,n,errors,sat,resets,site_n,site_m})std::cout<<" "<<x;
    for(auto &a:tally)std::cout<<" "<<a.right<<" "<<a.wrong;
    for(auto &a:site)std::cout<<" "<<a.right<<" "<<a.wrong;
    std::cout<<std::endl;
}
}
