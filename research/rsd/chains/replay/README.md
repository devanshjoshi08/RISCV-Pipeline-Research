# Reconstructing four perceptron addresses at retirement

**Exact on the tested stream, port feasibility unresolved.** The [preselected check](PLAN.md) used a_int with the [ordered, idiom-disabled control](../modern/ORDER.md). On all 309,995 conditional retirements, all **1,239,980** original full indices agreed with [independently generated addresses](replay.hpp). Before the training test the instrumented build replaced these four indices with the reconstructed row and sign selectors. All 24,287 attempted training updates consumed the substituted vector. The complete simulator log, 2.4M-instruction timing stream and identity counts matched the original byte for byte. Of 310,089 predictions, 94 had no commit callback by the final fetch. They are excluded from the address check and retained in occupancy. See [evidence](result.json).

The [Cambridge code](../BASELINES.md) provides the other seven indices, score, feature votes, arbiter metadata and lookup histories unchanged. The observer keeps all original records for comparison. No memory structure was physically removed or timed. The result is specific to this deterministic ordered control, including its use of true outcomes in the history callback. It does not establish equivalence for training in arbitrary execution order.

## Why the reconstruction works

The feature numbering below is zero-based in the pinned archive's `idioms/perceptron.h`, lines 948–984. Starting with zeros, use the state **before** applying each conditional. Let H be the full 64-bit PC hash used there. Update all histories even when no weights train.

| Feature | Original full index reconstructed | State advance |
|---|---|---|
| 6 MODHIST | H XOR M XOR (M >> 13) | If H mod 7 is zero, shift the 16-bit M left and append the outcome. |
| 8 BIAS | H | None. |
| 9 IMLI | H XOR I | If next PC exceeds PC, clear I on taken, otherwise increment it modulo 65,536. Hold I on all other branches. |
| 10 THIST | H XOR T | Shift the 13-bit T left and append the original TAGE vote, even when a different vote won. |

MODHIST folds two eight-bit chunks. The first fits below bit 13. Folding after the second gives M XOR (M >> 13). THIST covers exactly 13 bits and has no overflow. The filtered histories therefore agree by induction on the ordered conditional prefix. The adapter supplies PC, outcome and next PC, verifies the old forward flag, and saves the original TAGE vote before deleting its record. Recovery, wrong-path filtering or a missing record would require a new prefix argument. Recomputing the vote from current tables is unsafe.

## Partial bit ledger

The [prior analysis](../modern/PRIOR.md) packs nine 13-bit and two 12-bit effective addresses, with one sign selector included per address. Add 12 score bits and 11 feature votes to obtain 164 bits per live record. Regenerating bias alone gives 151. Removing the four addresses saves 13 + 13 + 12 + 12 = 50 bits, leaving **114 per record plus 45 shared bits**. The two 12-bit addresses ignore the top four bits of I and the top bit of T. Neither feeds back into retained bits, so 40 shared bits suffice for physical addresses. The live check used 45 for full-hash comparison. [Unit tests](unit.cc) separately check truncation. No minimality claim.

On a_int, depth 188 gives 30,832 packed bits, 28,388 with bias regenerated, or 21,477 with full replay. The [18-window ledger](ledger.json) applies the same formula to the observed FIFO peaks, which range from 63 to 511. Only a_int ran the intervention. These counts exclude other predictor arrays, PC, TAGE vote, identity, valid bits, forward status, arbiter, ports and recovery. They assume those inputs remain accessible. A separate record queue may have to copy them. As an example, needing an additional 64-bit PC per record for replay alone would erase the nominal 50-bit advantage.

## Service sensitivity after the exactness test

The engine permits [many retirements in one tick](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/uarchsim.cc#L365-L380). The observed peak is 181 conditional callbacks and separately 76 training attempts. [Aggregate traffic](bursts.xz) retains only an ascending sequence of little-endian tick (u32), prediction count (u16) and conditional retirement count (u16) triples. The following diagnostic holds all arrivals fixed. At each tick, enqueue retirements, serve an ordered prefix up to the stated width, then accept predictions. Hold a record from prediction through service. A lane processes a conditional record, including non-training cases. This is a service assumption for these controls, not a required number of SRAM ports.

| Records per tick | Delayed records | Max wait in ticks | Peak live + waiting | Packed bits | Replay bits |
|---:|---:|---:|---:|---:|---:|
| 1 | 273,232 | 302 | 332 | 54,448 | 37,893 |
| 2 | 202,284 | 90 | 188 | 30,832 | 21,477 |
| 4 | 149,357 | 45 | 188 | 30,832 | 21,477 |
| 8 | 120,690 | 22 | 188 | 30,832 | 21,477 |
| 16 | 80,935 | 11 | 188 | 30,832 | 21,477 |
| Unrestricted | 0 | 0 | 188 | 30,832 | 21,477 |

[Equal-width comparisons](pressure.json) retain a storage advantage, but one replay lane needs more record bits than unrestricted packed service. The sequential recurrences and PC hashing need either time or parallel prefix logic within a batch. Multiple training operations can also touch the same weight or threshold. Earlier or delayed visibility may change later predictions. The burst numbers are specific to this engine and are not measured delays in a realistic retirement pipeline. Stop at the exactness and storage result pending a matched bandwidth and cycle model.

## Verification

Run from the research/rsd directory with C++17 and assertions-enabled Python 3. The offline command checks each independent state component over its full domain, all eight boolean input combinations and four PCs, verifies the archive identities and rebuilds the pressure figures. Full live reconstruction additionally needs the [ordered predictor build](../modern/order.py), its original a_int output directory and the first integer trace. Use absolute paths. The scratch destination must be new.

```sh
python3 -B chains/replay/check.py
python3 -B chains/replay/run.py "$q/m2/retire" "$FIRST/int.gz" "$work/replay"
python3 -B chains/replay/check.py "$work/replay" --reference "$q/modern/retireA/a_int"
```

[run.py](run.py) copies the pinned predictor to scratch, adds checks and substitutions, and compiles with the original switches. [check.py](check.py) independently uses lists of recent bits, reconstructs in-order retirement from the maximum execution tick through each piece, truncates at last fetch, and checks owners, PCs, outcomes, timing, original indices and all retained summaries. The scratch observer contains full records and is excluded here. To regenerate summaries in a disposable copy, append `--emit` to the last command.
