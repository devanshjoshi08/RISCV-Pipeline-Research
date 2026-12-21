// Serial correct-path experiment. Histories hold the pre-event word.
#include "capacity.hpp"
#include "../../compact/loop.hpp"
#include "../../e23/phase.hpp"
#include "../theory/union.hpp"
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>

using U = std::uint32_t;
using Keys = std::array<U, 5>;
using Scores = std::array<U, 7>;
constexpr U raw=0, p2=1, p12=2, marker=3, count=4, lraw=5, lp12=6;

static void advance(Keys &h, bool y) {
    static const Phase two(30, 22, 2);
    static const PhaseUnion twelve(30, 22, 1u<<12);
    h[raw] = ((h[raw]<<1)|y) & 0x3fffffffu;
    h[p2] = two.next(h[p2], y);
    h[p12] = twelve.next(h[p12], y);
    const U z = twelve.next(h[marker], y);
    h[marker] = twelve.decode(z) | (z & (1u<<29));
    const U age = (h[count]&1u)==y ? std::min(255u, (h[count]>>22)+1) : 0u;
    h[count] = (h[raw]&0x3fffffu) | (age<<22);
}

struct Event { U offset; bool y; Keys h; };

struct Episode {
    std::vector<Event> events;
    U size, start;
    Keys oracle{};
    Episode(const std::string &word, U m, bool split) {
        size = m*word.size();
        start = size*std::max(32u, (299+size)/size);
        Keys h{};
        for (U i=0; i<start+size; ++i) {
            U j=i%word.size();
            bool y=(word[j]=='T') != (i%size == size-1);
            events.push_back({split ? 4*j : 0, y, h});
            advance(h, y);
        }
        assert(h==events[start].h);
        for (U k=0; k<5; ++k) {
            std::unordered_map<std::uint64_t, std::array<U,2>> freq;
            for (U i=start; i<events.size(); ++i) {
                auto &e=events[i];
                ++freq[(std::uint64_t(e.offset)<<30) | e.h[k]][e.y];
            }
            for (auto &f:freq) oracle[k]+=std::min(f.second[0],f.second[1]);
        }
        if (word.size()==1) {
            U n=size-1;
            assert(oracle[raw]==(n>30) && oracle[marker]==(n>30));
            assert(oracle[p2]==(n>157) && oracle[p12]==(n>157));
            assert(oracle[count]==(n>256));
        }
    }
};

struct Trial {
    CompactTage<6,false> core[5];
    CompactTage<6,true> reduced[2];
    LoopControl loop;
    Scores misses{}, exits{};

    void run(const Episode &ep, U base) {
        for (U part=0; part<=64; ++part) {
            U lo=part ? ep.start : 0, hi=part ? ep.events.size() : ep.start;
            for (U j=lo; j<hi; ++j) {
                const auto &e=ep.events[j];
                const U pc=base+e.offset;
                if (part) {
                    bool last=(j+1==hi);
                    const int prediction=loop.predict(pc);
                    for (U k=0; k<5; ++k) {
                        U bad=core[k].predict(pc, e.h[k]) != e.y;
                        misses[k]+=bad;
                        if (last) exits[k]+=bad;
                    }
                    for (U k=0; k<2; ++k) {
                        U h=e.h[k?p12:raw];
                        U bad=(prediction<0 ? reduced[k].predict(pc, h) : prediction) != e.y;
                        misses[lraw+k]+=bad;
                        if (last) exits[lraw+k]+=bad;
                    }
                }
                for (U k=0; k<5; ++k) core[k].train(pc,e.h[k],e.y);
                reduced[0].train(pc,e.h[raw],e.y);
                reduced[1].train(pc,e.h[p12],e.y);
                loop.train(pc,e.y);
            }
        }
        for (U k=0; k<=lp12; ++k) assert(exits[k]<=64 && exits[k]<=misses[k]);
    }
};

int main() {
    std::cout << "p,word,n,pcs,base,warm";
    for (auto prefix : {"best_", "errors_", "exit_"})
        for (auto model : {"raw", "p2", "p12", "marker", "count", "loop_raw", "loop_p12"}) {
            if (std::string(prefix)=="best_" && std::string(model).find("loop")==0) continue;
            std::cout << ',' << prefix << model;
        }
    std::cout << '\n';
    for (int p : {1,2,3,4,5,6,7,8,12}) {
        std::set<int> lengths{3,4,8,16};
        for (int c : {12,22,30,64,96,128,157,192,256,320})
            for (int d : {-1,0,1,2})
                if (int m=(c+1)/p+d; m>=3) lengths.insert(m);
        for (int tail=1; tail<=(p>=5?2:1); ++tail)
            for (bool complement : {false,true}) {
                std::string word=std::string(p-tail, complement?'T':'N')+
                                 std::string(tail, complement?'N':'T');
                for (int m:lengths) for (int split=0; split<=(p>1); ++split) {
                    Episode ep(word,m,split);
                    for (U i=0; i<8; ++i) {
                        U base=0x2000+4*257*i;
                        Trial t;
                        t.run(ep,base);
                        std::cout << p << ',' << word << ',' << ep.size-1 << ',' << (split?p:1)
                                  << ',' << base << ',' << ep.start/ep.size;
                        for (auto n:ep.oracle) std::cout << ',' << n;
                        for (auto n:t.misses) std::cout << ',' << n;
                        for (auto n:t.exits) std::cout << ',' << n;
                        std::cout << '\n';
                    }
                }
            }
    }
}
