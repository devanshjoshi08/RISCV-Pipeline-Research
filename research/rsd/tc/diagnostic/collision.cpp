// Post-hoc observation of the preselected constant stream at the cap boundary.
// Read the unmodified learner's private probe via its existing test-fixture hook.
#include "capacity.hpp"
#include "../theory/union.hpp"
#include <iomanip>
#include <iostream>

struct CompactTageTest {
    static void inspect(unsigned n) {
        CompactTage<6,false> model;
        const PhaseUnion p12(30,22,1u<<12);
        unsigned h=0;
        for (unsigned episode=0; episode<96; ++episode) {
            for (unsigned j=0; j<=n; ++j) {
                const bool y=j<n;
                if (episode==95 && (j==8 || j>=156)) {
                    auto q=model.lookup(8192,h);
                    unsigned fold=(h ^ (h>>14) ^ (h>>28)) & 0x3fff;
                    std::cout << n << ',' << j << ',' << std::hex << h << ',' << fold << std::dec
                              << ',' << int(q.key[3].index) << ',' << int(q.key[3].tag)
                              << ',' << q.hit << ',' << q.other << ',' << q.provider
                              << ',' << q.prediction << ',' << y << '\n';
                }
                model.train(8192,h,y);
                h=p12.next(h,y);
            }
        }
    }
};
int main() {
    std::cout << "n,prior_taken,key_hex,fold_hex,index,tag,hit,other,provider,prediction,actual\n";
    for (unsigned n:{156,157,158}) CompactTageTest::inspect(n);
}
