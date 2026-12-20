# Conventional loop control

The [C++17 header](loop.hpp) implements an independent PC-based adjunct. Its SHA-256 digest is `731edcaf904588fd4ec8d9514a223627d54604b3dbe78545770ab009f4a28435`. Only synthetic tests informed this control. The design follows the run-length, partial-tag, confidence and age ideas in [Seznec's CBP 2016 paper, section 3](https://jilp.org/cbp2016/paper/AndreSeznecLimited.pdf) and the [loop component included in the CBP 2025 simulator](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h#L1616-L1749). The transition filter, geometry, replacement details and confidence thresholds are specific to this control.

```cpp
LoopControl loop;
// On each conditional, obtain both predictions before updating either model.
const int vote = loop.predict(pc);
const bool prediction = vote < 0 ? primaryDirection : vote != 0;
loop.train(pc, taken);
// The separate primary predictor also trains on every conditional.
```

The API expects a four-byte-aligned byte PC. The return values are −1 for abstention, 0 for not taken and 1 for taken. The loop model never sees the primary prediction or its correctness. Each candidate direction must be computed independently. When paired with a full 4,096-bit direction predictor this stronger comparator has **4,608 logical bits**, excluding any history or pipeline state.

## State and update

| Storage | Width | Bits |
|---|---|---:|
| Three skewed ways of four entries | 12 tag + 10 previous run + 10 current run + 3 confidence + 3 age + 1 body direction + 1 valid | 480 |
| PC-indexed admission filter | 16 × (1 valid + 1 previous outcome) | 32 |
| **Total** | No other counters or replacement state | **512** |

Each lookup compares three tags at distinct XOR-derived row indices. The first hit wins. A miss can allocate only on a direction change in the small filter, so a stable branch need not occupy a loop entry. Filter collisions can create or suppress admissions. An empty slot is preferred, then a slot at age zero. If all three are protected, their ages fall by one. The next opportunity retries. Correctly recurring loops refresh age at each matching exit and periodically during long confident runs. Other branches can lose protection under competition.

A run has 2–1,023 same-direction outcomes followed by one opposite exit. The stored run length excludes that exit. Admission on an exit may initially guess the polarity backward. A direction change after zero or one body outcome restarts learning with the new polarity. A complete run sets confidence to one. Equal runs raise it, saturating at seven. A vote requires seven confirmations counting the first completed run, or at least two completed runs whose combined length including exits reaches 128. The latter test uses the saturating confidence times the last period. An unexpected exit starts learning the new count. An unexpected continuation revokes confidence immediately. A 1,024th consecutive body outcome invalidates the entry to prevent wraparound.

## Cost and limits

Each prediction needs parallel indexed reads, tag checks, a count comparison, a confidence test and a final multiplexer. The confidence test can use comparisons with fixed thresholds for the seven confidence values. Training can write multiple age counters, one loop entry and the transition filter. A trace grants immediate feedback after every executed conditional, including when the model abstains. This is optimistic for repeated branches with unresolved prior iterations. A pipelined core would need speculative count management and recovery or a measured delayed-update design. No timing or storage cost for speculative state is included.

The [synthetic tests](loop_test.cpp) passed optimized and sanitized builds. They cover both polarities, counts from 2 to 1,023, early and late exits, irregular and alternating sequences, overflow, tag/index uniqueness in a 64 KiB region, conflicts and admission.

```sh
out=$(mktemp -d)
clang++ -std=c++17 -O2 -Wall -Wextra -Werror -pedantic loop_test.cpp -o "$out/loop"
"$out/loop"
clang++ -std=c++17 -O1 -g -fsanitize=undefined,address loop_test.cpp -o "$out/san"
"$out/san"
```
