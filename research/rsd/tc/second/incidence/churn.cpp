// Sequential proxy only. Every identity update predicts once and trains all tables.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using U = uint32_t;
using L = uint64_t;
using Columns = std::array<U, 40>;

struct Entry {
    unsigned char state = 0;
    bool last = false, valid = false;
    void train(bool y) {
        if (!valid) state = y ? 2 : 1;
        else if (y && state < 3) ++state;
        else if (!y && state) --state;
        last = y;
        valid = true;
    }
};

struct Score {
    U total=0, last=0, two=0, cold=0;
    void visit(Entry &e, bool base, bool y) {
        ++total;
        last += (e.valid ? e.last : base) != y;
        two += (e.valid ? e.state >= 2 : base) != y;
        cold += !e.valid;
        e.train(y);
    }
};

struct Slot {
    Entry e;
    U tag=0;
    L recentWord=0;
};

struct Bank {
    Columns cols{};
    std::array<Slot,256> rows{};
    std::vector<Entry> unlimited = std::vector<Entry>(1u<<17);
    std::unordered_map<L,Entry> expanded;
    Score direct, hashed, exact;
    U conflicts=0, conflictWrong=0, overwrites=0, aliasHits=0, changes=0;
    U nativeColdWrong=0, projectedColdWrong=0;
    void visit(U addr, L history, bool base, bool y) {
        U word=history&0xffffffu;
        for (U j=0; j<40; ++j)
            if ((history>>(24+j))&1u) word ^= cols[j]<<24;
        U idx=0, tag=addr&511u;
        for (U j=0;j<3;++j) idx ^= (addr>>(8*j))&255u;
        for (U j=0;j<32;++j) {
            idx ^= ((word>>j)&1u) << (j%8);
            tag ^= (((word>>j)^(word>>((j+1)%32)))&1u) << (j%9);
        }
        L key=(L(addr)<<32)|word;
        Slot &s=rows[idx];
        Entry &u=unlimited[idx|(tag<<8)];
        Entry &e=expanded[key];
        nativeColdWrong += !u.valid && base != y;
        projectedColdWrong += !e.valid && base != y;
        if (s.e.valid && s.tag==tag) {
            assert(u.valid);
            aliasHits += s.recentWord != key;
        } else {
            overwrites += s.e.valid;
            if (u.valid) {
                ++conflicts;
                conflictWrong += base != y;
            }
            s.tag=tag;
            s.e=Entry{};
        }
        changes += (s.e.valid ? s.e.state>=2 : base) != (u.valid ? u.state>=2 : base);
        s.recentWord=key;
        direct.visit(s.e,base,y);
        hashed.visit(u,base,y);
        exact.visit(e,base,y);
    }
    void report(U index, U baseErr, U packetErr) const {
        assert(direct.cold == hashed.cold+conflicts && direct.total == hashed.total);
        assert(exact.cold==expanded.size() && direct.total==exact.total);
        assert(direct.two>=nativeColdWrong+conflictWrong && hashed.two>=nativeColdWrong);
        assert(exact.two>=projectedColdWrong);
        std::cout<<index<<' '<<direct.total<<' '<<baseErr<<' '<<packetErr
                 <<' '<<exact.cold<<' '<<hashed.cold<<' '<<direct.cold<<' '<<overwrites
                 <<' '<<conflicts<<' '<<conflictWrong<<' '<<aliasHits<<' '<<changes
                 <<' '<<nativeColdWrong<<' '<<projectedColdWrong
                 <<' '<<direct.last<<' '<<hashed.last<<' '<<exact.last
                 <<' '<<direct.two<<' '<<hashed.two<<' '<<exact.two<<'\n';
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::array<Bank,4> banks;
    for(auto &b:banks) for(U &v:b.cols) {
        std::cin>>v;
        assert(std::cin && v<256);
    }
    std::array<U,4096> bias{};
    U baseErr=0, packetErr=0;
    std::string label;
    while(std::cin>>label) {
        assert(label=="EVENT");
        U addr, y, pred;
        L h;
        std::cin>>std::hex>>addr>>h>>std::dec>>y>>pred;
        assert(std::cin && y<=1 && pred<=1 && addr<(1u<<31));
        U &v=bias[addr&4095u];
        bool base=v>=2;
        for(auto &b:banks) b.visit(addr,h,base,y);
        baseErr += base!=y;
        packetErr += y!=pred;
        if (y && v<3) ++v;
        else if (!y && v) --v;
    }
    assert(std::cin.eof());
    for(U i=0;i<4;++i) banks[i].report(i,baseErr,packetErr);
}
