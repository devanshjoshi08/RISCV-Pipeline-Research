#include <cstdio>
#include <cassert>
#include "policy.hpp"
#include "union.hpp"
struct CompactTageTest {
    static void run(bool encoded,unsigned body) {
        const unsigned x=0x1100,y=0x1200;
        const unsigned saturated=(1u<<30)-1;
        PhaseUnion codec(30,22,1u<<12);
        CompactTage t;
        auto k=t.lookup(x,saturated),l=t.lookup(y,saturated);
        assert(k.bimodal!=l.bimodal && k.key[3].index==l.key[3].index && k.key[3].tag!=l.key[3].tag);
        assert(k.bimodal!=t.lookup(body,0).bimodal && l.bimodal!=t.lookup(body,0).bimodal);
        unsigned h=0,ends=0,inside=0;
        auto advance=[&](bool bit){ h=encoded?codec.next(h,bit):(((h<<1)|bit)&saturated); };
        for(unsigned n=0;n<1024;n++) {
            for (unsigned j=0;j<160;j++) {
                const auto probe=t.lookup(body,h);
                if (body==0x1008)
                    for (int b=0;b<4;++b)
                        for (auto exitkey:{k.key[b],l.key[b]})
                            assert(probe.key[b].index!=exitkey.index || probe.key[b].tag!=exitkey.tag);
                const auto key=probe.key[3];
                assert(key.index!=k.key[3].index || (key.tag!=k.key[3].tag && key.tag!=l.key[3].tag));
                if (!t.predict(body,h)) ++inside;
                t.train(body,h,true);
                advance(true);
            }
            assert(h==saturated);
            const unsigned pc=(n&1)?y:x;
            ends+=unsigned(t.predict(pc,h));
            t.train(pc,h,false);
            if (rule && !FALLBACK) {
                auto e=t.bank[3][k.key[3].index];
                assert(t.base[k.bimodal]==2 && t.base[l.bimodal]==2);
                assert(e.valid && !e.useful && e.ctr==3 && e.tag==((n&1)?l.key[3].tag:k.key[3].tag));
            }
            advance(false);
        }
        printf("%04x,%s,%s,%u,%u,%u,%u,%u\n",body,encoded?"P12":"raw",rule?(FALLBACK?"fallback":"exit"):"ordinary",
               k.key[3].index,k.key[3].tag,l.key[3].tag,inside,ends);
        if (rule && !FALLBACK) assert(inside==0 && ends==1024);
        else if (rule || body==0x1008) assert(inside==0 && ends==2);
        else assert(inside==1 && ends==3);
    }
};
int main(int argc,char **argv) {
    assert(argc==2);
    for (unsigned body : {0x100cu,0x1008u}) CompactTageTest::run(std::atoi(argv[1])==38,body);
}
