# Compact TAGE control

The [header](tage.hpp) implements an independent, small TAGE-family comparison for consecutive prediction and training of executed conditional branches. The model was fixed on 20 December 2026 before the reserved CBP windows were decoded. No application traces were used to tune it. The SHA-256 digest of the frozen header is `e3819f3f77d5c0c50c8baf3490335ac5b800b74336fbcca961a53c49c58aefdc`.

```cpp
CompactTage predictor;
std::uint64_t history = 0;
// For each conditional branch in execution order
bool predicted = predictor.predict(pc, history);
predictor.train(pc, history, taken);
history = (history << 1) | taken;
```

Pass a 32-bit byte PC for a four-byte-aligned instruction. Only the newest 30 outcome bits affect the predictor. Training repeats the same lookup before changing any state. The caller must supply the same history and avoid intervening training. A delayed or speculative implementation would need a separate design for saved predictions, allocation conflicts and recovery.

## Storage

| Component | Contents | Logical bits |
|---|---|---:|
| Bimodal | 512 private two-bit counters | 1,024 |
| Tagged banks | Four banks of 64 entries with one valid bit, three direction bits, one usefulness bit and 6, 6, 7 and 8 tag bits respectively | 3,008 |
| Alternate selection | Eight five-bit saturating counters | 40 |
| Allocation | One eight-bit shift register with feedback | 8 |
| Aging | One 16-bit conditional-branch counter | 16 |
| **Total** | **4,072 table bits and 24 control bits** | **4,096** |

External history requires another 30 bits, for 4,126 logical bits including history. The C++ representation uses host-sized fields. This budget excludes memory padding, pipeline state, ports, recovery, branch targets, return prediction and logic.

## Prediction and update

The provider is the longest matching tag among histories of 2, 5, 12 and 30 conditionals, with a PC-indexed bimodal fallback. The alternate is the next shorter match or the base. Each bank folds PC and history using XORs. The combined index and tag preserve the low 6 + tag-width bits of history for a fixed PC and fixed older outcomes. The longest history compresses 30 bits into 14. Partial tags can produce false hits. For independent uniform tags and fully occupied banks, the chance of at least one unrelated match would be about 4.23%. Real PC and history distributions invalidate that independence assumption.

The base starts weak taken. On a weak tagged match, the selector for that bank and alternate confidence class can choose the alternate. The chooser starts one step toward using the provider and learns on disagreements involving a weak provider. The provider always trains. An unprotected provider also trains its alternate. A disagreement marks the provider useful exactly when its direction is correct. Both choices refer to the values before training.

A miss by both the final prediction and provider requests one longer entry. Allocation usually searches shortest eligible first. A deterministic 255-state generator occasionally defers an occupied first slot to reduce repeated conflicts. Protected entries survive and strong unprotected entries move one step toward weaker confidence. New entries start weak in the observed direction. Failed allocation clears protection in contested slots. Every 256 conditionals the aging counter selects one slot for a usefulness clear and skips banks that may already be written. The scan visits each slot once per 65,536 conditionals before skips.

## Relationship to other predictors

[Seznec and Michaud (2006)](https://jilp.org/vol8/v8paper1.pdf) establish the tagged geometric organization. The weak-provider decision and alternate updates are related to [gem5's TAGE base](https://github.com/gem5/gem5/blob/stable/src/cpu/pred/tage_base.cc#L501-L569). The three-bit counter, single usefulness bit and confidence protection follow techniques described in [Seznec's CBP 2016 paper, sections 2 and 2.1](https://jilp.org/cbp2016/paper/AndreSeznecLimited.pdf). Our indexing, small history lengths, aging and distribution of bits are design choices. There is no loop predictor, path history or statistical corrector. This model makes no claim to reproduce a championship configuration.

The [earlier RSD tagged control](../experiments/tagged.svh) has three 128-entry banks, four-bit tags and two-bit direction counters. This comparison spends capacity on tags, confidence, a fourth history and alternate selection. A 2,048-entry two-bit bimodal or gshare table can instead spend the full budget on direct counters. Relative accuracy remains an empirical question.

## Implementation limits and tests

A lookup needs parallel reads of the base and four tagged banks, tag tests, identification of the top two matches and final choice. A possible pipeline separates index generation and array reads from comparison and selection. Timing, throughput and area were not measured. A training event can update the provider, alternate, chooser and multiple longer banks. Simultaneous prediction and training may require extra read bandwidth, write scheduling, bypassing and conflict handling. The sequential model charges no cycle penalty.

From this directory, run the synthetic [tests](test.cpp) with a C++17 compiler.

```sh
out=$(mktemp -d)
clang++ -std=c++17 -O2 -Wall -Wextra -Werror -pedantic test.cpp -o "$out/test"
"$out/test"
clang++ -std=c++17 -O1 -g -fsanitize=undefined,address test.cpp -o "$out/san"
"$out/san"
```

Both builds passed. The tests exercise counter saturation, weak-provider selection, allocation pressure, aging, history truncation, low-bit key uniqueness, the allocation generator period and learning a repeating loop. These are deterministic checks of the trace model. They do not establish hardware performance or application accuracy.

See the [512-bit independent loop control](loop.md) for a separate adjunct.
