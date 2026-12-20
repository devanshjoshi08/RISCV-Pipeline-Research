// Direction-only, deterministic instruction-ordered tests. One invocation per cohort.
#include "../compact/tage.hpp"
#include "../compact/loop.hpp"
#include "../e23/phase.hpp"
#include "variable.hpp"
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using U = std::uint32_t;
using H = std::uint64_t;
struct Event {
    U pc, ordinal;
    std::uint8_t y;
    int loop;
    H raw;
    U phase, noage;
};
using Canonical = VaryTage<512,2,5,12,30>;
using Wide = VaryTage<512,2,6,20,64>;

struct CompactTageTest {
    static void test() {
        // The joint index and tag should see all 64 bits. In a 14-bit fold,
        // inputs 14 apart give the same contribution to the longest key.
        const auto key=[](H h) {
            auto k=Wide::makeKey<3,64,8>(0,h);
            return U(k.index)*256+k.tag;
        };
        for (unsigned i=0; i<64; ++i) {
            assert(key(H{1}<<i)!=key(0));
            assert(key(H{1}<<i)==key(H{1}<<(i%14)));
        }
        assert(key(H{1}<<63)!=key(H{1}<<31));
        // Enumerate the default 30-bit longest bank at PC zero. Changing PC
        // XORs a fixed pair of masks into all keys and preserves equality.
        std::set<U> long_keys, short_keys;
        Phase ph(30,22,2,1);
        for (U pat=0;pat<4;++pat) {
            const U repeat=ph.extend(pat);
            std::set<U> ages;
            for (U age=0;age<128;++age) {
                const U ext = repeat^(age<<22);
                assert(ph.full(ext) && !ph.full(ext^ph.high));
                auto a=Canonical::makeKey<3,30,8>(0,ext);
                auto b=Canonical::makeKey<3,30,8>(0,ext^ph.high);
                const U joint=256u*a.index+a.tag;
                ages.insert(joint);
                long_keys.insert(joint);
                short_keys.insert(256u*b.index+b.tag);
            }
            assert(ages.size()==128);
        }
        assert(long_keys.size()==256 && short_keys==long_keys);
        CompactTage original;
        Canonical canonical;
        H h=0;
        U v=23;
        for (int step=0; step<24000; ++step) {
            v=v*1664525u+1013904223u;
            U pc=(v>>24)*4;
            const auto a=original.lookup(pc,h);
            const auto b=canonical.lookup(pc,h);
            assert(a.bimodal==b.bimodal && a.hit==b.hit && a.other==b.other);
            assert(a.prediction==b.prediction && a.provider==b.provider && a.alternate==b.alternate);
            for (int j=0;j<4;++j)
                assert(a.key[j].index==b.key[j].index && a.key[j].tag==b.key[j].tag);
            bool y=((v>>15)&1);
            original.train(pc,h,y);canonical.train(pc,h,y);
            h=(h<<1)|y;
        }
    }
};

static std::vector<Event> read(const std::string &path) {
    std::vector<Event> ev;
    std::ifstream stream(path,std::ios::binary);
    Event b{};
    LoopControl loop;
    Phase sat(30,22,2,1),noage(30,22,2,3);
    while (stream.read(reinterpret_cast<char*>(&b),9)) {
        assert((b.pc&3)==0 && b.y<=1 && b.ordinal && (ev.empty() || ev.back().ordinal<b.ordinal));
        b.loop=loop.predict(b.pc);
        ev.push_back(b);
        loop.train(b.pc,b.y);
        b.raw=(b.raw<<1)|b.y;
        b.phase=sat.next(b.phase,b.y);
        b.noage=noage.next(b.noage,b.y);
        assert(sat.decode(b.phase)==(b.raw&sat.low));
        assert(noage.decode(b.noage)==(b.raw&sat.low));
        if (!sat.repeat(b.phase)) assert(b.phase==(b.raw&sat.mask) && b.noage==b.phase);
    }
    assert(stream.eof() && stream.gcount()==0 && !ev.empty());
    return ev;
}
struct Counts {
    U misses=0, used=0, saves=0, costs=0;
    U corrected=0, regressed=0, corrected_key=0, regressed_key=0;
    void record(bool tage, int loop, bool outcome, bool raw_error, bool changed) {
        const bool use=loop>=0;
        const bool wrong=(use ? bool(loop) : tage)!=outcome;
        misses+=wrong;
        used+=use;
        saves+=use && !wrong && tage!=outcome;
        costs+=use && wrong && tage==outcome;
        corrected+=raw_error && !wrong;
        regressed+=!raw_error && wrong;
        corrected_key+=changed && raw_error && !wrong;
        regressed_key+=changed && !raw_error && wrong;
    }
};
template<unsigned A,unsigned B,unsigned C,unsigned D>
static void screen(const std::vector<Event>& ev, const std::string& name, U warm) {
    for (U delay : {0,16}) {
        std::vector<std::array<bool,3>> original(ev.size());
        for (unsigned mode : {0,1,3}) {
            if (D==64 && mode) continue;
            VaryTage<512,A,B,C,D> main;
            VaryTage<256,A,B,C,D> reduced;
            std::array<Counts,3> totals{};
            const auto hist=[=](const Event &e)->H {
                return mode==1 ? H(e.phase) : mode==3 ? H(e.noage) : e.raw;
            };
            U measured=0,head=0,different=0;
            for (U i=0; i<ev.size(); ++i) {
                const auto& b=ev[i];
                while (head<i && ev[head].ordinal+delay<b.ordinal) {
                    const auto& t=ev[head++];
                    main.train(t.pc,hist(t),t.y);
                    reduced.train(t.pc,hist(t),t.y);
                }
                if (b.ordinal<=warm) continue;
                ++measured;
                const bool changed=mode && hist(b)!=(b.raw&0x3fffffffu);
                different+=changed;
                bool x=main.predict(b.pc,hist(b)), z=reduced.predict(b.pc,hist(b));
                if (!mode) original[i]={x!=b.y,z!=b.y,(b.loop>=0?bool(b.loop):z)!=b.y};
                totals[0].record(x,-1,b.y,original[i][0],changed);
                totals[1].record(z,-1,b.y,original[i][1],changed);
                totals[2].record(z,b.loop,b.y,original[i][2],changed);
            }
            assert(totals[1].misses+totals[2].costs==totals[2].misses+totals[2].saves);
            for (int j=0; j<3; ++j) {
                const auto& t=totals[j];
                std::cout<<name<<','<<A<<'-'<<B<<'-'<<C<<'-'<<D<<','
                         <<(mode==1?"phase":mode==3?"noage":"raw")<<','
                         <<(j==0?"tage":j==1?"small":"loop")<<','<<delay<<','
                         <<measured<<','<<t.misses<<','<<t.used<<','<<t.saves<<','<<t.costs<<','
                         <<different<<','<<t.corrected<<','<<t.regressed<<','
                         <<t.corrected_key<<','<<t.regressed_key<<'\n';
            }
        }
    }
}
int main(int argc,char** argv) {
    assert(argc>2);
    CompactTageTest::test();
    const U warm=std::stoul(argv[1]);
    std::cout<<"program,schedule,encoding,model,delay,branches,misses,loop_used,loop_saved,loop_cost,changed_key,corrected,regressed,corrected_changed,regressed_changed\n";
    for (int i=2;i<argc;++i) {
        std::string path=argv[i],name=path.substr(path.rfind('/')+1);
        assert(name.size()>3 && name.substr(name.size()-3)==".br");
        name.resize(name.size()-3);
        const auto ev=read(path);
        screen<1,3,10,30>(ev,name,warm);
        screen<2,5,12,30>(ev,name,warm);
        screen<4,8,15,30>(ev,name,warm);
        screen<6,10,18,30>(ev,name,warm);
        screen<2,6,20,64>(ev,name,warm);
        screen<4,10,25,64>(ev,name,warm);
        screen<2,5,12,64>(ev,name,warm);
        std::cout.flush();
    }
}
