#ifndef RSD_COMPACT_LOOP_HPP
#define RSD_COMPACT_LOOP_HPP

#include <cstdint>

// Independent loop adjunct. A run consists of repeated outcomes followed by
// one exit in the opposite direction. Addresses are four-byte-aligned byte PCs.
struct LoopControl {
    int predict(std::uint32_t pc) const {
        const Key k = key(pc);
        for (unsigned way=0; way<3; ++way) {
            const Entry &e = ways[way][k.rows[way]];
            if (!e.valid || e.tag != k.tag) continue;
            if (!confident(e)) return -1;
            return int(e.count == e.trip ? !e.body : e.body);
        }
        return -1;
    }

    void train(std::uint32_t pc, bool taken) {
        const Key k = key(pc);
        // The primary predictor is independent. Admit potential loops on
        // transitions, using only two bits per filter slot (valid and last).
        Last &f = filter[k.slot];
        const bool changed = f.valid && f.taken != taken;
        f = Last{true,taken};

        Entry *victim = nullptr;
        for (unsigned way=0; way<3; ++way) {
            Entry &e = ways[way][k.rows[way]];
            if (e.valid && e.tag == k.tag) {
                observe(e,taken);
                return;
            }
            if (!e.valid) victim = &e;
            else if (!victim && e.age == 0) victim = &e;
        }
        if (!changed) return;
        if (victim) {
            *victim = Entry{k.tag,0,1,0,2,taken,true};
        } else {
            // Every candidate was occupied and protected. Decay all three
            // ages on this failed insertion. A later transition can retry.
            for (unsigned way=0; way<3; ++way) --ways[way][k.rows[way]].age;
        }
    }

private:
    friend struct LoopControlTest;
    using U32 = std::uint32_t;
    struct Entry {
        std::uint16_t tag, trip, count;
        std::uint8_t confidence, age;
        bool body, valid;
    };
    struct Last { bool valid, taken; };
    struct Key { unsigned rows[3]; std::uint16_t tag; unsigned slot; };
    Entry ways[3][4]{};
    Last filter[16]{};
    static_assert(3*4*(12+10+10+3+3+1+1) + 16*2 == 512,"Loop state budget");

    static Key key(U32 pc) {
        const U32 w = pc >> 2;
        // A tag contains word bits 2..13 folded with higher bits. Each
        // skewed row retains bits 0..1 under a distinct XOR of upper bits.
        const U32 upper = (w >> 2) ^ (w >> 14) ^ (w >> 26);
        return Key{{(w ^ upper ^ (w >> 10)) & 3u,
                    (w ^ (upper >> 3) ^ (w >> 16)) & 3u,
                    (w ^ (upper >> 6) ^ (w >> 22)) & 3u},
                   std::uint16_t(upper & 4095u),
                   (w ^ (w >> 4) ^ (w >> 8) ^ (w >> 12) ^ (w >> 20)) & 15u};
    }

    static bool confident(const Entry &e) {
        return e.trip >= 2 && (e.confidence == 7 ||
             (e.confidence >= 2 && unsigned(e.confidence)*(e.trip+1u) >= 128u));
    }

    static void observe(Entry &e,bool taken) {
        if (taken == e.body) {
            // A continuation at the expected exit revokes confidence now.
            if (e.trip != 0 && e.count == e.trip) {
                e.trip=0;
                e.confidence=0;
                e.age=1;
            }
            if (e.count==1023) {
                e=Entry{}; // unsupported run length, never wrap to a short run
                return;
            }
            ++e.count;
            if (confident(e) && (e.count & 7u)==0 && e.age<7) ++e.age;
            return;
        }

        if (e.count < 2) {
            // One outcome or back-to-back exits cannot establish a loop.
            // This also recovers when admission happened on the exit itself.
            e.body=taken;
            e.count=1;
            e.trip=0;
            e.confidence=0;
            e.age=1;
            return;
        }
        if (e.count == e.trip) {
            if (e.confidence < 7) ++e.confidence;
            e.age=7;
        } else {
            e.age=e.trip ? 1 : 3;
            e.trip=e.count;
            e.confidence=1;
        }
        e.count=0; // the opposite outcome just closed the run
    }
};
#endif
