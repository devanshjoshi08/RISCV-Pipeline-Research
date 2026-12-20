// Full binary truth table in the same order as tb.sv.
#include "history.hpp"
#include <cstdlib>
#include <iostream>

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    const unsigned mode = std::atoi(argv[1]), shape = std::atoi(argv[2]);
    if (mode > 7 || shape > 3) return 1;
    const auto update = [mode](unsigned h, bool y) {
        return advance(h,y,mode == 6 ? 5 : 4,mode == 6 ? 1 : mode);
    };
    for (unsigned v=0; v<16384; ++v) {
        unsigned h=v%1024u;
        const bool y0=v&1024u, y1=v&2048u, en0=v&4096u, en1=v&8192u;
        if (shape==0 || en0) h=update(h,y0);
        if (shape>=2 && en1 && !(shape==3 && en0 && y0)) h=update(h,y1);
        if (h>=1024u) return 1;
        std::cout << std::hex << h << '\n';
    }
}
