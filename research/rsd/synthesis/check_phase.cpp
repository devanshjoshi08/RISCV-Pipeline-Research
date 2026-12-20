#include "Vphase_unit.h"
#include "phase.hpp"
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>

int main() {
    Vphase_unit dut;
    using U = std::uint32_t;
    std::mt19937 random(20261220);
    U checks = 0;
    auto verify = [&](const Phase &q,U h,bool y) {
        const U expected = q.next(h & q.mask,y);
        dut.h = h;
        dut.y = y;
        dut.w = q.w;
        dut.k = q.k;
        dut.p = q.p;
        dut.policy = q.mode;
        dut.eval();
        if (expected != dut.result || (dut.result & ~q.mask)) {
            std::cerr << q.w << ' ' << q.k << ' ' << q.p << ' ' << q.mode
                      << " h=" << h << " y=" << y << " expected=" << expected
                      << " actual=" << dut.result << '\n';
            throw std::runtime_error("phase mismatch");
        }
        ++checks;
        return expected;
    };
    for (U m=0; m<=3; ++m) for (U k=2; k<=8; ++k) for (U p=1; p<=k/2; ++p) {
        Phase q(10,k,p,m);
        for (U h=0; h<1024; ++h) for (bool y : {false,true}) {
            verify(q,h,y);
            verify(q,h|0x3ffffc00u,y);
        }
    }
    std::cout << "PASS W=10 exhaustive and high-bit contamination checks " << checks << '\n';
    const U previous = checks;
    for (U m=0; m<=3; ++m) for (U k : {20,22,24,26}) for (U p : {1,2,3,4,6,8}) {
        Phase q(30,k,p,m);
        U h = 0;
        for (U i=0; i<10000; ++i) {
            verify(q,random()&q.mask,random()&1u);
            bool y = i%2000 < 1280 ? (h>>(p-1))&1u : random()&1u;
            h = verify(q,h,y);
        }
        // Exercise every motif and every phase value in both directions.
        for (U tail=0; tail<(1u<<p); ++tail) for (U age=0; age<=q.phase; ++age) {
            const U rich = q.extend(tail) ^ (age << k);
            verify(q,rich,false);
            verify(q,rich,true);
        }
    }
    std::cout << "PASS W=30 sampled, periodic and full phase checks " << checks-previous << '\n';
    dut.final();
}
