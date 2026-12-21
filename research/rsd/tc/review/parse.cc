// Decode the uncompressed CBP windows without calling the simulator's reader.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
#ifdef NDEBUG
#error enable assertions
#endif

using U=std::uint64_t;
using B=unsigned char;
constexpr U mask=(1ull<<40)-1;
constexpr U high=1ull<<39;
struct Period {
    unsigned p, ell=167;
    U full=0, changed=0, marked=0, counted=0, saturated=0;
    explicit Period(unsigned p):p(p) {}
    void check(U raw,bool y) {
        U pattern=0;
        for (unsigned j=0;j<40;++j) pattern|=((raw>>(j%p))&1ull)<<j;
        full+=ell>=40;
        assert((raw==pattern)==(ell>=40));
        if (ell>=40 && ell<167) {
            changed++;counted++;
        } else if (ell==167) {
            saturated++;
        } else if (ell>=32 && ((raw^pattern)&high)==0) {
            changed++;marked++;
        }
        ell=((raw>>(p-1))&1)==y?std::min(ell+1,167u):p;
    }
};
struct Counts {
    U n=0, nt=0, backward=0, known_resets=0, unknown_nt=0, stock_255=0, seen_255=0;
    void print() const {
        for (U t:{n,nt,backward,known_resets,unknown_nt,stock_255,seen_255}) std::cout<<','<<t;
    }
};
int main() {
    std::vector<B> x(100000000);
    std::cin.read(reinterpret_cast<char*>(x.data()),x.size());
    assert(std::cin.eof()); x.resize(std::cin.gcount());
    std::size_t at=0;
    auto byte=[&](){return x.at(at++);};
    auto word=[&](){
        U t=0;
        for (unsigned k=0;k<8;k++) t|=U(byte())<<(8*k);
        return t;
    };
    std::unordered_map<U,U> taken;
    std::set<U> pcs, ambig;
    Counts split[2];
    Period p2(2),p12(12);
    unsigned stock=0, seen=0;
    U first_sat=0, raw=0;
    for (unsigned i=1;i<=2400000;i++) {
        U pc=word();
        auto op=byte();
        assert(op<12 && op!=8);
        if (op==1 || op==2) at+=10+(op==2);
        if ((op>=3 && op<=5) || op>=9) {
            B tk=byte();
            U npc=tk ? word() : pc+4;
            assert(tk<=1 && pc+4>pc);
            if (op==3) {
                assert(tk==(npc!=pc+4));
                auto &c=split[i>400000];
                pcs.insert(pc);
                c.n++;
                c.stock_255+=stock==255;
                c.seen_255+=seen==255;
                bool back=npc<pc;
                c.backward+=back;
                p2.check(raw,back);
                p12.check(raw,back);
                raw=(2*raw+back)&mask;
                if (tk) {
                    auto it=taken.emplace(pc,npc).first;
                    if (it->second!=npc) ambig.insert(pc);
                    it->second=npc;
                    if (back) {
                        stock=std::min(255u,stock+1);
                        seen=std::min(255u,seen+1);
                        if (stock==255 && !first_sat) first_sat=i;
                    }
                } else {
                    assert(!back);
                    ++c.nt;
                    if (!taken.count(pc)) ++c.unknown_nt;
                    else if (taken.at(pc)<pc) {seen=0;++c.known_resets;}
                }
            }
        }
        unsigned in=byte();
        at+=in;
        unsigned out=byte();
        unsigned values=0;
        for (unsigned j=0;j<out;j++) {
            auto reg=byte();
            values+=reg>=32&&reg<64 ? 16:8;
        }
        at+=values;
    }
    assert(at==x.size());
    U active=0;
    for (const auto& kv:taken) active+=kv.second<kv.first;
    std::cout<<active<<','<<pcs.size()<<','<<taken.size()<<','<<ambig.size()<<','<<first_sat;
    split[0].print();split[1].print();
    for (auto p:{p2,p12}) {
        assert(p.full==p.counted+p.saturated);
        assert(p.changed==p.counted+p.marked);
        for (auto t:{p.full,p.changed,p.marked,p.counted,p.saturated}) std::cout<<','<<t;
    }
    std::cout<<'\n';
}
