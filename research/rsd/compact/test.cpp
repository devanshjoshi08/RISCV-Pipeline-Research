// Unit tests only. This file does not read workload traces.
#include "tage.hpp"
#include <cassert>
#include <cstdio>
#include <set>

#ifdef NDEBUG
#error Enable checks when testing CompactTage.
#endif

struct CompactTageTest {
    using P = CompactTage;
    using E = P::Entry;

    static void updates() {
        P p;
        assert(p.predict(0,0) && p.lookup(0,0).hit == -1);
        p.train(0,0,false);
        assert(!p.predict(0,0) && p.lookup(0,0).hit == 0 && p.base[0]==1);
        for (int i=0; i<10; ++i) p.train(0,0,false);
        assert(p.base[0]==0 && p.bank[0][0].ctr==0);
        p.bank[0][0].ctr = 4;
        p.preferAlt[1] = 16;
        assert(!p.predict(0,0));
        p.train(0,0,true); // provider correct, fallback incorrect
        assert(p.bank[0][0].ctr==5 && p.bank[0][0].useful);
        assert(p.preferAlt[1]==15 && p.base[0]==1 && p.lookup(0,0).hit==0);
        for (int i=0; i<10; ++i) p.train(0,0,true);
        assert(p.bank[0][0].ctr==7 && p.base[0]==1);
        p.bank[2][0]=E{0,0,false,true};
        p.bank[3][0]=E{0,4,false,true};
        const auto q=p.lookup(0,0);
        assert(q.hit==3 && q.other==2 && q.weak && q.prediction && !q.alternate);
        p.train(0,0,false);
        assert(p.preferAlt[7]==16 && p.bank[3][0].ctr==3);
        p.bank[3][0].ctr=4;
        assert(!p.predict(0,0)); // weak prediction now yields to alternate
    }

    static void pressure() {
        P p;
        for (auto &b:p.bank) b[0]=E{1,7,true,true};
        assert(p.lookup(0,0).hit==-1); // wrong tags in all four addressed entries
        p.train(0,0,false);
        for (auto &b:p.bank) assert(!b[0].useful && b[0].ctr==7);
        p.base[0]=2;
        p.train(0,0,false);
        for (auto &b:p.bank) assert(b[0].ctr==6 && b[0].tag==1);
        P a;
        a.bank[0][1]=E{0,7,true,true};
        for (int i=0;i<256;++i) a.train(0,0,true);
        assert(!a.bank[0][1].useful);
        P r;
        std::set<unsigned> states;
        for (int i=0; i<255; ++i) {
            states.insert(r.random);
            r.allocate(r.lookup(0,0),false);
        }
        assert(states.size()==255 && r.random==0x5b);
    }

    static void aliases() {
        P p;
        constexpr unsigned hist[] = {2,5,12,30}, tags[] = {6,6,7,8};
        for (unsigned b=0; b<4; ++b) {
            auto key=[&](unsigned pc, std::uint64_t h) {
                const auto k=p.lookup(pc,h).key[b];
                assert(k.index<64 && k.tag<(1u<<tags[b]));
                return unsigned(k.tag)*64+k.index;
            };
            std::set<unsigned> seen;
            for(unsigned i=0; i<4096; ++i) assert(seen.insert(key(i*4,0x57)).second);
            seen.clear();
            for(unsigned i=0; i<(1u<<(b==3 ? 14 : hist[b])); ++i)
                assert(seen.insert(key(0x4004,i)).second);
            for(unsigned i=0; i<64; ++i)
                assert((key(0,1ull<<i)!=key(0,0)) == (i<hist[b]));
        }
    }

    static void stream() {
        P p, other;
        std::uint64_t h=0;
        unsigned errs=0;
        for (unsigned n=0; n<131072; ++n) {
            const bool outcome=n%13!=12;
            auto bit=p.predict(0x4010,h);
            assert(bit==other.predict(0x4010,h ^ 0xffffffffc0000000ull));
            if(n>=256) errs+=bit!=outcome;
            p.train(0x4010,h,outcome);
            other.train(0x4010,h ^ 0xffffffffc0000000ull,outcome);
            h=(h<<1)|outcome;
        }
        assert(errs==0 && p.age==0);
        for(auto &b:p.bank) for (auto &e:b) assert(e.ctr<=7 && (!e.useful || e.valid));
        for(auto v:p.base) assert(v<=3);
        for(auto v:p.preferAlt) assert(v<=31);
    }
};

int main() {
    CompactTageTest::updates();
    CompactTageTest::pressure();
    CompactTageTest::aliases();
    CompactTageTest::stream();
    std::puts("Passed CompactTage update, allocation, alias and history checks.");
}
