#include "models.hpp"
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>

#ifdef NDEBUG
#error Enable assertions
#endif

// Unpacked scalar oracles. These encode state transitions independently of
// the nibble and tag packing in models.hpp, with word PC and suffix indices.
struct YagsOracle {
    struct Entry { int tag = -1; int ctr = 0; };
    std::array<int,1024> choices;
    Entry bank[2][128]{};
    YagsOracle() { choices.fill(2); }
    bool event(unsigned word, unsigned hist, bool taken) {
        int &c = choices[word % 1024];
        const bool bias = c > 1;
        auto &e = bank[bias ? 0 : 1][(word % 128) ^ (hist % 128)];
        const int tag = word % 32;
        const bool hit = e.tag == tag;
        const bool predicted = hit ? e.ctr > 1 : bias;
        const int delta = taken ? 1 : -1;
        if (!(hit && bias != taken && predicted == taken))
            c = std::clamp(c + delta, 0, 3);
        if (hit) e.ctr = std::clamp(e.ctr + delta, 0, 3);
        else if (taken != bias) e = {tag, taken ? 2 : 1};
        return predicted;
    }
};

struct GehlOracle {
    int weights[4][256]{};
    bool event(unsigned word, unsigned hist, bool taken) {
        const unsigned folded[4] = {word/256, word/32, word/128, word/512};
        const unsigned path[4] = {0, (hist%2)*128, (hist%8)*8, (hist%256) ^ ((hist%1024)/256*16)};
        unsigned slots[4];
        int votes = 0;
        for (int t=0; t<4; ++t) {
            slots[t] = (word ^ folded[t] ^ path[t]) % 256;
            votes += 1 + 2*weights[t][slots[t]];
        }
        const bool predicted = votes >= 0;
        if (predicted != taken || std::abs(votes)<8) {
            for (int t=0; t<4; ++t) {
                int &weight = weights[t][slots[t]];
                weight = std::clamp(weight + (taken ? 1 : -1), -8, 7);
            }
        }
        return predicted;
    }
};

struct BaselinesTest {
    static void yags() {
        const unsigned p=0x1000, h=0x19;
        Yags y;
        assert(y.predict(p,h) && !y.lookup(p/4,h).hit);
        y.train(p,h,true);  // strong taken
        y.train(p,h,false); // weak taken, exception is not taken
        assert(!y.predict(p,h) && y.lookup(p/4,h).hit);
        assert(y.predict(p,h^1));
        assert(y.predict(p+4,h^1)); // same index, different tag
        y.train(p,h,false);
        assert(y.lookup(p/4,h).choice == 2); // correct override preserves bias
        y.train(p,h,true);
        assert(!y.predict(p,h)); // hysteresis in the exception
        y.train(p,h,true);
        assert(y.predict(p,h));
        y.train(p+4,h^1,false); // replace tag in not-taken cache
        assert(!y.lookup(p/4,h).hit);
        y.train(p+4,h^1,false);
        y.train(p+4,h^1,true);
        assert(y.lookup((p+4)/4,h^1).hit && y.predict(p+4,h^1)); // taken cache
        assert(y.predict(p+4,(h^1)+128));
        assert(Yags::step(0,false)==0 && Yags::step(3,true)==3);
    }

    static void gehl() {
        Gehl g;
        const auto z = Gehl::indices(0,0);
        for (unsigned bit=0; bit<64; ++bit) {
            const auto slots = Gehl::indices(0,std::uint64_t(1)<<bit);
            const unsigned lengths[] = {0,1,3,10};
            for (unsigned i=0; i<4; ++i) assert((z[i]!=slots[i]) == (bit<lengths[i]));
        }
        assert(g.score(z)==2 && g.predict(0,0));
        g.train(0,0,false);
        assert(g.score(z)==-2 && !g.predict(0,0));
        g.train(0,0,false);
        g.train(0,0,false);
        assert(g.score(z)==-6); // correct and confident
        g.train(0,0,true);
        assert(g.score(z)==-2); // wrong and confident
        g.tables[0][0]=0x87;
        g.tables[1][0]=0x08;
        g.tables[2][0]=0;
        g.tables[3][0]=0;
        assert(g.score(z)==1);
        g.train(0,0,true);
        assert(g.counter(0,0)==7 && g.counter(0,1)==-8);
        g.tables[1][0]=8;
        g.tables[2][0]=0;
        g.tables[3][0]=15;
        assert(g.score(z)==0 && g.predict(0,0)); // exact tie
        g.train(0,0,false);
        assert(g.counter(1,0)==-8 && g.counter(1,1)==0);
    }

    static void differential() {
        Yags y;
        Gehl g;
        YagsOracle yr;
        GehlOracle gr;
        std::uint64_t h=0;
        std::uint32_t seed=0x12345678;
        for (unsigned n=0;n<200000;++n) {
            seed = 1664525u*seed + 1013904223u;
            const unsigned pc = n%4 == 0 ? (seed & 0x7cu) : (seed & 0xfffffffcu);
            const bool taken = ((seed >> 21) & 1u) != 0;
            assert(y.predict(pc,h) == yr.event(pc/4, static_cast<unsigned>(h),taken));
            assert(g.predict(pc,h) == gr.event(pc/4, static_cast<unsigned>(h),taken));
            y.train(pc,h,taken);
            g.train(pc,h,taken);
            h = (h << 1) | taken;
            if (n%1000 != 999) continue;
            for (unsigned w=0;w<1024;++w)
                assert(y.lookup(w,0).choice == static_cast<unsigned>(yr.choices[w]));
            for (unsigned i=0;i<2;++i) for (unsigned j=0;j<128;++j) {
                const auto &e = yr.bank[i][j];
                const unsigned a = y.exceptions[i][j];
                assert(e.tag<0 ? a==0 : a==unsigned(128 + e.tag*4 + e.ctr));
            }
            for (unsigned i=0;i<4;++i) for (unsigned j=0;j<256;++j)
                assert(g.counter(i,j)==gr.weights[i][j]);
        }
    }
};

int main() {
    BaselinesTest::yags();
    BaselinesTest::gehl();
    BaselinesTest::differential();
    std::cout << "PASS: Yags and Gehl, 4096 bits each, directed tests and 200000 events each\n";
}
