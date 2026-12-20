#ifndef RSD_COMPACT_TAGE_HPP
#define RSD_COMPACT_TAGE_HPP

#include <array>
#include <cstdint>

// Serial, conditional-only trace model. Pass the same byte PC and pre-branch
// outcome history to predict and train. Bit zero is the most recent outcome.
// See README.md for encoding, storage, precedence and hardware assumptions.
struct CompactTage {
    CompactTage() {
        base.fill(2);       // weak taken
        preferAlt.fill(15); // weak preference for the longest match
    }

    bool predict(std::uint32_t pc, std::uint64_t history) const {
        return lookup(pc, history).prediction;
    }

    void train(std::uint32_t pc, std::uint64_t history, bool taken) {
        const Probe q = lookup(pc, history);
        // All eligibility and choice tests refer to state before training.
        if (q.hit < 0) {
            update(base[q.bimodal], taken, 3);
        } else {
            Entry &main = bank[q.hit][q.key[q.hit].index];
            if (!main.useful) {
                if (q.other < 0) update(base[q.bimodal], taken, 3);
                else update(bank[q.other][q.key[q.other].index].ctr, taken, 7);
            }
            if (q.provider != q.alternate) {
                if (q.weak) update(preferAlt[q.selector], q.alternate == taken, 31);
                main.useful = q.provider == taken;
            }
            update(main.ctr, taken, 7);
        }

        // A correct, overridden provider needs no additional entry.
        if (q.prediction != taken && q.provider != taken && q.hit < 3)
            allocate(q, taken);

        // One aging attempt every 256 events. Skip a busy bank. Provider and
        // alternate are at or below hit, allocation can touch longer banks.
        ++age;
        if ((age & 255u) == 0) {
            const int b = age >> 14;
            const bool trying = q.prediction != taken && q.provider != taken;
            if (b != q.hit && b != q.other && !(trying && b > q.hit))
                bank[b][(age >> 8) & 63u].useful = false;
        }
    }

private:
    friend struct CompactTageTest;
    using U8 = std::uint8_t;
    using U32 = std::uint32_t;
    struct Entry {
        U8 tag = 0, ctr = 0;
        bool useful = false, valid = false;
    };
    struct Key { U8 index, tag; };
    struct Probe {
        Key key[4];
        unsigned bimodal;
        int hit = -1, other = -1;
        unsigned selector = 0;
        bool provider, alternate, prediction, weak = false;
    };
    std::array<U8,512> base;
    Entry bank[4][64]{};
    std::array<U8,8> preferAlt;
    U8 random = 0x5b;
    std::uint16_t age = 0;
    static_assert(512*2 + 64*(6+6+7+8 + 4*(1+3+1)) + 8*5 + 8+16 == 4096,
                  "Logical state accounting");

    static void update(U8 &v, bool up, U8 max) {
        if (up) { if (v < max) ++v; }
        else if (v) --v;
    }

    // Fold older outcomes into 6+T bits. The two following XOR steps
    // preserve those bits jointly, avoiding redundant index and tag folds.
    template<unsigned B, unsigned L, unsigned T>
    static Key makeKey(U32 word, U32 h) {
        constexpr unsigned width = 6+T, mask = (1u << T)-1;
        h &= (1u << L)-1;
        const U32 folded = h ^ (h >> width) ^ (h >> (2*width));
        const U32 high = (folded >> 6) & mask;
        const U32 idxHist = (folded ^ high ^ (high >> 6)) & 63u;
        const U32 tagHist = high ^ ((idxHist << 1) | (idxHist >> 5));
        const U32 idxPC = word ^ (word >> (6+B)) ^ (word >> 13)
                              ^ (word >> 19) ^ (word >> 25);
        const U32 tagPC = (word >> 6) ^ (word >> (12+B)) ^ (word >> 18) ^ (word >> 24);
        return {U8((idxPC ^ idxHist) & 63u), U8((tagPC ^ tagHist) & mask)};
    }

    Probe lookup(U32 pc, std::uint64_t history) const {
        const U32 w = pc >> 2, h = U32(history);
        Probe q;
        q.bimodal = (w ^ (w >> 9) ^ (w >> 18) ^ (w >> 27)) & 511u;
        q.key[0] = makeKey<0, 2,6>(w,h);
        q.key[1] = makeKey<1, 5,6>(w,h);
        q.key[2] = makeKey<2,12,7>(w,h);
        q.key[3] = makeKey<3,30,8>(w,h);
        for (int b=3; b>=0; --b) {
            const Entry &e = bank[b][q.key[b].index];
            if (e.valid && e.tag == q.key[b].tag) {
                if (q.hit < 0) q.hit = b;
                else { q.other = b; break; }
            }
        }
        q.alternate = base[q.bimodal] >= 2;
        q.prediction = q.provider = q.alternate;
        if (q.hit < 0) return q;
        bool strong = base[q.bimodal] == 0 || base[q.bimodal] == 3;
        if (q.other >= 0) {
            const U8 a = bank[q.other][q.key[q.other].index].ctr;
            q.alternate = a >= 4;
            strong = a <= 1 || a >= 6;
        }
        const U8 v = bank[q.hit][q.key[q.hit].index].ctr;
        q.selector = 2u * unsigned(q.hit) + unsigned(strong);
        q.provider = v >= 4;
        q.weak = v == 3 || v == 4;
        q.prediction = q.weak && preferAlt[q.selector] >= 16 ? q.alternate : q.provider;
        return q;
    }

    void allocate(const Probe &q, bool taken) {
        // Vary the starting depth to break repeated collisions. Only skip an
        // occupied first candidate, and reconsider it if the others are busy.
        random = U8((random >> 1) ^ ((random & 1u) ? 0xb8u : 0u));
        const int first = q.hit+1;
        const bool skip = first < 3 && (random & 3u) == 0
                       && bank[first][q.key[first].index].valid;
        for (int step=first; step<4; ++step) {
            const int b = skip ? (step==3 ? first : step+1) : step;
            Entry &e = bank[b][q.key[b].index];
            if (e.useful) continue;
            if (e.valid && (e.ctr <= 1 || e.ctr >= 6)) {
                update(e.ctr, e.ctr < 4, 7);  // give a strong entry another chance
                continue;
            }
            e = Entry{q.key[b].tag, U8(taken ? 4 : 3), false, true};
            return;
        }
        // No replaceable candidate. Relax protection under local pressure.
        for (int b=first; b<4; ++b) bank[b][q.key[b].index].useful = false;
    }
};
#endif
