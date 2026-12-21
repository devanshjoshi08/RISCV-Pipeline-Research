// Drive the two RTL ports independently. Compare circular differences folded in chunks.
#include "Vprobe.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <initializer_list>

using U64 = std::uint64_t;

static unsigned fold(U64 x, unsigned bits) {
    unsigned v = 0;
    while (x) {
        v ^= x & ((1u << bits) - 1);
        x >>= bits;
    }
    return v;
}

static unsigned reference(unsigned a, U64 h, unsigned w, unsigned mode) {
    const U64 mask = ~U64(0) >> (64 - w);
    const U64 x = h & mask;
    const U64 rot = (x >> 1) | ((x & 1) << (w - 1));
    const unsigned r = fold(a & 0xffffff, 8) ^ fold(x, 8);
    const unsigned t = (a & 511) ^ fold(x ^ rot, 9);
    unsigned k = (t << 8) | r;
    if (w <= 16) {
        const unsigned y = (h >> w) & mask;
        const unsigned e = (x == y), u = y & 1, d = (x ^ (x >> 1)) & 1;
        constexpr unsigned R = 0x80, T = 0x10000, Q = R | T;
        const unsigned changes[] = {0, e*Q, u*Q, e*T, e*R, e*T + u*R, d*Q};
        k ^= changes[mode];
    }
    return k;
}

static void verify(unsigned a, U64 h, unsigned mode, unsigned bank, unsigned rtl) {
    const unsigned expected = reference(a, h, 4u << bank, mode);
    if (rtl != expected) {
        std::fprintf(stderr, "Error at PC=%x history=%llx mode=%u bank=%u RTL=%x expected=%x\n",
                     a, static_cast<unsigned long long>(h), mode, bank, rtl, expected);
        std::exit(1);
    }
}

static U64 sample(unsigned w, unsigned x, unsigned delta, U64 high) {
    return (high << (2*w)) | (U64(x ^ delta) << w) | x;
}

int main(int argc, char **argv) {
    if (argc != 2 || std::strncmp(argv[1], "+window=", 8)) return 1;
    const unsigned mode = std::atoi(argv[1]+8);
    if (mode > 6) return 1;
    Verilated::commandArgs(argc, argv);
    Vprobe dut;
    unsigned n = 0;
    for (unsigned w : {4u, 8u, 16u}) {
        const unsigned mask = (1u << w)-1;
        for (unsigned x = 0; x <= mask; ++x) {
            for (unsigned d = 0; d < 3; ++d) {
                ++n;
                dut.predPC = (n * 0x9e3779b9u) & 0x7fffffff;
                dut.writePC = (n * 0xabcd4123u + 531) & 0x7fffffff;
                dut.predHist = sample(w, x, d, 0x4c9af3b28419c3e7ULL ^ n);
                dut.writeHist = sample(w, x ^ mask, (d + 1) % 3, 0xb302c45a67da87f9ULL ^ n);
                dut.eval();
                for (unsigned i = 0; i < 5; ++i) {
                    verify(dut.predPC, dut.predHist, mode, i, dut.readKey[i]);
                    verify(dut.writePC, dut.writeHist, mode, i, dut.writeKey[i]);
                }
            }
        }
    }
    dut.final();
    std::printf("Mode %u verified %u vectors x 2 ports x 5 banks\n", mode, n);
    return n == 197424 ? 0 : 1;
}
