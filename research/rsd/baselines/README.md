# Small YAGS and GEHL controls

[models.hpp](models.hpp) contains two serial direction predictors fixed before
using application traces. The SHA-256 digest is
`08a474498d1fb476d69b20eec47645fa60341497197a57d9f7c268d18d43d501`.
No application results were used to set model parameters.

```cpp
Yags predictor;  // Or Gehl
std::uint64_t history = 0;
// For each executed conditional branch in order
bool prediction = predictor.predict(pc, history);
predictor.train(pc, history, taken);
history = ((history << 1) | taken) & 1023u;
```

Use a four-byte-aligned 32-bit byte address. Bit zero of history holds the
most recent outcome. Train with the same pre-branch PC and history before
training any other branch. Training recomputes the read-only lookup. Each
object is a packed 512 bytes with a compile-time size check. Each model is
charged the common external ten-bit history for a total of 4,106 bits.
Both designs start with a taken prediction.

| Component | Encoding | Bits |
| --- | --- | ---: |
| Yags choice | 1,024 two-bit counters | 2,048 |
| Yags direction exceptions | Two direct-mapped banks of 128 entries, each with one valid bit, five tag bits and a two-bit counter | 2,048 |
| **Yags total excluding history** | | **4,096** |
| **Gehl total excluding history** | Four tables of 256 signed four-bit counters | **4,096** |

## Yags

[A. N. Eden and T. Mudge, *The YAGS Branch Prediction Scheme*, MICRO 1998](https://american.cs.ucdavis.edu/academic/readings/papers/yags.pdf),
sections 2, 3 and 4.3, describe the bias update exception, tagged direction
caches and the relation between cache depth and history. This version uses
direct mapping. Let `w = pc >> 2`. The choice is indexed by the low ten bits
of `w`, initially weak taken. A taken bias consults the not-taken cache and a
not-taken bias consults the taken cache. A hit supplies the direction, otherwise
use the bias. Each bank XORs the seven most recent outcomes with the low seven
bits of `w`. This keeps the direct-mapped history length equal to the index
width and leaves three external history bits unused. The low five bits of
`w` form the tag. The original paper describes six to eight bits. Here one
bit of the eight-bit entry explicitly distinguishes an invalid cold entry.

Update the choice toward the outcome unless a correct exception overrode a
wrong bias. Update the selected direction counter on every hit. On a miss
allocate only for an outcome contrary to the pre-update bias, installing a
weak counter in that direction. The other bank is unchanged. Counters saturate
at 0 and 3. Cold state and allocation strength are explicit implementation
choices.

## Gehl

[A. Seznec, *Analysis of the O-Geometric History Length Branch Predictor*, ISCA 2005](https://pages.cs.wisc.edu/~isca2005/papers/06B-03.PDF),
sections 3.1–3.1.2, give the GEHL rule, four-bit counter option and fixed
threshold equal to the number of tables. See also
[Seznec's GEHL description, section 3.2](https://jilp.org/vol9/v9paper7.pdf#page=4).
This is the basic GEHL algorithm with a short history. It omits O-GEHL's
adaptive history and threshold mechanisms. There is no path history.

Use lengths 0, 1, 3 and 10, the rounded geometric sequence from 1 to 10
plus an address-only bank. The local hash choices use the low eight bits
of the following expressions, where `h` holds ten bits and `^` means XOR.

| Length | Index before truncation |
| ---: | --- |
| 0 | `w ^ (w >> 8)` |
| 1 | `w ^ (w >> 5) ^ ((h & 1) << 7)` |
| 3 | `w ^ (w >> 7) ^ ((h & 7) << 3)` |
| 10 | `w ^ (w >> 9) ^ h ^ ((h >> 8) << 4)` |

The counters start at zero. Form `S = 2 + sum(counters)` to center the
asymmetric range −8 through 7. Predict taken for `S >= 0`. Update all four
on a miss or when `abs(S) < 4`, saturating each toward the outcome.
A high-confidence correct prediction changes no state.

## Verification and scope

Run from this directory with a C++17 compiler.

```sh
out=$(mktemp -d)
clang++ -std=c++17 -O2 -Wall -Wextra -Werror -pedantic test.cpp -o "$out/test"
"$out/test"
clang++ -std=c++17 -O1 -g -fsanitize=undefined,address test.cpp -o "$out/san"
"$out/san"
```

Both builds passed with Apple Clang 21.0.0. [The test](test.cpp) exercises
tag collisions and replacement, correct overrides, hysteresis, saturation,
history truncation, score ties and the confidence threshold. For each predictor
it compares every prediction on 200,000 deterministic synthetic events to a
separate unpacked implementation and checks the full state every 1,000 events.

These are immediate-update functional controls. They omit speculative state,
recorded predictions, simultaneous updates, port conflicts, latency, logic area,
energy and target prediction. A hardware YAGS implementation can read three
arrays in parallel, followed by tag comparison and choice. A hardware GEHL
lookup reads four banks and sums four weights. Updating can require a write
in all four banks. Equal direction-state bits do not imply equal hardware cost.
