#include "loop.hpp"
#include "tage.hpp"
#include <cassert>
#include <cstdio>
#include <set>

#ifdef NDEBUG
#error Enable checks for LoopControl tests.
#endif

struct LoopControlTest {
    using Loop=LoopControl;
    static constexpr unsigned pc=0x2010;
    static void run(Loop &l,unsigned count,bool body) {
        for(unsigned i=0;i<count;++i) l.train(pc,body);
        l.train(pc,!body);
    }
    static void regular(unsigned count,bool body) {
        Loop l;
        assert(l.predict(pc)==-1);
        for(unsigned i=0;i<8;++i) run(l,count,body);
        for(unsigned i=0;i<count;++i) {
            assert(l.predict(pc)==int(body));
            assert(l.predict(pc)==int(body)); // pure lookup
            l.train(pc,body);
        }
        assert(l.predict(pc)==int(!body));
        l.train(pc,!body);
        assert(l.predict(pc)==int(body));
    }
    static void limits() {
        Loop l;
        for(unsigned i=0;i<5000;++i) {
            l.train(pc,true);
            assert(l.predict(pc)==-1);
        }
        for(unsigned i=0;i<5000;++i) {
            l.train(pc,i%2);
            assert(l.predict(pc)==-1);
        }
        for(unsigned i=0;i<12;++i) {
            run(l,1024,true);
            assert(l.predict(pc)==-1);
        }
        for(unsigned i=0;i<12;++i) {
            run(l,i%2 ? 7 : 9,true);
            assert(l.predict(pc)==-1);
        }
    }
    static void changes() {
        Loop l;
        for(int i=0;i<8;++i) run(l,5,true);
        assert(l.predict(pc)==1);
        run(l,3,true);
        assert(l.predict(pc)==-1); // premature exit
        for(int i=0;i<8;++i) run(l,3,true);
        assert(l.predict(pc)==1);
        for(int i=0;i<3;++i) l.train(pc,true);
        assert(l.predict(pc)==0);
        l.train(pc,true); // late exit
        assert(l.predict(pc)==-1);
        l.train(pc,false);
        for(int i=0;i<8;++i) run(l,4,true);
        assert(l.predict(pc)==1);
        l.train(pc,false); // two exits in a row
        assert(l.predict(pc)==-1);
        for(int i=0;i<8;++i) run(l,4,false);
        assert(l.predict(pc)==0);
    }
    static void confidence() {
        Loop shortRun,longRun;
        for(int i=1;i<=10;++i) {
            run(shortRun,3,true);
            run(longRun,63,true);
            assert(shortRun.predict(pc)==(i>=8 ? 1 : -1));
            assert(longRun.predict(pc)==(i>=3 ? 1 : -1));
        }
    }
    static void tags() {
        for(unsigned way=0;way<3;++way){
            std::set<unsigned> seen;
            for(unsigned w=0;w<16384;++w) {
                auto k=Loop::key(w*4);
                assert(k.tag<4096 && k.rows[way]<4 && k.slot<16);
                assert(seen.insert(k.tag*4u+k.rows[way]).second);
            }
        }
    }
    static void conflicts() {
        Loop l;
        const auto k=Loop::key(pc);
        for(unsigned i=0;i<3;++i)
            l.ways[i][k.rows[i]]=Loop::Entry{std::uint16_t(k.tag^1),3,0,7,1,true,true};
        l.filter[k.slot]=Loop::Last{true,false};
        assert(l.predict(pc)==-1);
        l.train(pc,true); // no replaceable candidate
        for(unsigned i=0;i<3;++i) assert(l.ways[i][k.rows[i]].age==0);
        l.train(pc,false);
        const auto &e=l.ways[0][k.rows[0]];
        assert(e.valid && e.tag==k.tag && !e.body && e.count==1 && e.age==2);
        assert(l.predict(pc)==-1);
        // A miss without an observed transition cannot allocate.
        Loop untouched;
        untouched.train(pc,false);
        untouched.train(pc,false);
        for(unsigned i=0;i<3;++i) assert(!untouched.ways[i][k.rows[i]].valid);
    }
};

int main() {
    for(unsigned n: {2,3,5,19,64,255,256,511,512,1023}) {
        LoopControlTest::regular(n,true);
        LoopControlTest::regular(n,false);
    }
    LoopControlTest::limits();
    LoopControlTest::changes();
    LoopControlTest::confidence();
    LoopControlTest::tags();
    LoopControlTest::conflicts();
    std::puts("Passed LoopControl regularity, polarity, confidence, bounds and alias checks.");
}
