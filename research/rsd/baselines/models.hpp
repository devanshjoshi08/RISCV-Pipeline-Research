#ifndef RSD_BASELINES_MODELS_HPP
#define RSD_BASELINES_MODELS_HPP

#include <array>
#include <cstdint>

// Serial conditional-only models. Use byte PC, bit zero newest and the same
// pre-branch history for predict() and train(), without intervening writes.
// See README.md for source papers, adaptations and state accounting.
struct Yags {
    static constexpr unsigned logical_bits = 1024 * 2 + 2 * 128 * (1 + 5 + 2);

    Yags() { choices.fill(0xaa); } // four weak-taken counters per byte

    bool predict(std::uint32_t pc, std::uint64_t history) const {
        return lookup(pc >> 2, history).prediction;
    }

    void train(std::uint32_t pc, std::uint64_t history, bool taken) {
        const unsigned word = pc >> 2;
        const Probe q = lookup(word, history);
        // Keep a bias that was overridden by a correct exception.
        if (q.bias == taken || q.prediction != taken) {
            const unsigned shift = (word & 3u) * 2;
            auto &byte = choices[(word >> 2) & 255u];
            byte = static_cast<std::uint8_t>((byte & ~(3u << shift)) |
                                              (step(q.choice, taken) << shift));
        }
        // The old bias selects the opposite direction bank for this event.
        auto &entry = exceptions[!q.bias][q.index];
        if (q.hit) {
            entry = static_cast<std::uint8_t>((entry & 0xfcu) | step(entry & 3u, taken));
        } else if (q.bias != taken) {
            entry = static_cast<std::uint8_t>(q.key | (taken ? 2u : 1u));
        }
    }

private:
    friend struct BaselinesTest;
    std::array<std::uint8_t, 256> choices{};
    std::array<std::array<std::uint8_t, 128>, 2> exceptions{};

    struct Probe {
        unsigned choice, index, key;
        bool bias, hit, prediction;
    };

    static unsigned step(unsigned c, bool taken) {
        return taken ? (c == 3 ? 3 : c+1) : (c == 0 ? 0 : c-1);
    }

    Probe lookup(unsigned word, std::uint64_t history) const {
        const unsigned choice = (choices[(word >> 2) & 255u] >> (2 * (word & 3u))) & 3u;
        const bool bias = choice >= 2;
        const unsigned index = (word ^ static_cast<unsigned>(history)) & 127u;
        const unsigned key = 0x80u | ((word & 31u) << 2); // valid and tag
        const unsigned entry = exceptions[!bias][index];
        const bool hit = (entry & 0xfcu) == key;
        return {choice, index, key, bias, hit, hit ? (entry & 2u) != 0 : bias};
    }
};

struct Gehl {
    static constexpr unsigned logical_bits = 4 * 256 * 4;

    bool predict(std::uint32_t pc, std::uint64_t history) const {
        return score(indices(pc, history)) >= 0;
    }

    void train(std::uint32_t pc, std::uint64_t history, bool taken) {
        const auto slots = indices(pc, history);
        const int sum = score(slots);
        if ((sum >= 0) == taken && (sum >= threshold || sum <= -threshold)) return;
        for (unsigned i = 0; i < 4; ++i) {
            const unsigned slot = slots[i];
            const int old = counter(i, slot);
            const int next = taken ? (old == 7 ? 7 : old+1) : (old == -8 ? -8 : old-1);
            const unsigned shift = 4 * (slot & 1u);
            auto &byte = tables[i][slot >> 1];
            byte = static_cast<std::uint8_t>((byte & ~(15u << shift)) |
                                              ((static_cast<unsigned>(next) & 15u) << shift));
        }
    }

private:
    friend struct BaselinesTest;
    static constexpr int threshold = 4;
    std::array<std::array<std::uint8_t, 128>, 4> tables{};
    using Slots = std::array<unsigned, 4>;

    static Slots indices(std::uint32_t pc, std::uint64_t history) {
        const unsigned w = pc >> 2;
        const unsigned h = static_cast<unsigned>(history) & 1023u;
        // Lengths 0, 1, 3, 10. Distinct PC folds and bit placements per bank.
        return {{(w ^ (w >> 8)) & 255u,
                 (w ^ (w >> 5) ^ ((h & 1u) << 7)) & 255u,
                 (w ^ (w >> 7) ^ ((h & 7u) << 3)) & 255u,
                 (w ^ (w >> 9) ^ h ^ ((h >> 8) << 4)) & 255u}};
    }

    int counter(unsigned i, unsigned slot) const {
        const int bits = (tables[i][slot >> 1] >> (4 * (slot & 1u))) & 15;
        return bits < 8 ? bits : bits-16;
    }

    int score(const Slots &slots) const {
        int sum = 2; // center the four signed counters at zero
        for (unsigned i = 0; i < 4; ++i) sum += counter(i, slots[i]);
        return sum;
    }
};

static_assert(Yags::logical_bits == 4096 && sizeof(Yags) == 512, "YAGS state");
static_assert(Gehl::logical_bits == 4096 && sizeof(Gehl) == 512, "GEHL state");
#endif
