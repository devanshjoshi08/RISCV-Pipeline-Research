# Cross-PC load-value replication and adversarial controls

Independently implemented from the event protocol supplied by the interactions lane. No access to its implementation was needed. The preliminary statistic reproduces exactly. There is no IPC, energy or novelty claim.

## Data and replication

Each of 14 SPEC CPU 2026 ChampSim v2 prefixes contributes its first 1.8M macro records, with the first 300k as warmup. Each record is 512 bytes. Inputs are SHA-checked against [the local prefix manifest](../../inputs/spec26_prefix.csv). These are equally weighted short prefixes from one SimPoint per program, not weighted benchmark-suite results. The separate byte audit (`quality.csv`) uses 2M macros per input. It finds zero contradictions in 45,701,103 reads of previously seen bytes, including 19,822,038 where the preceding byte access was a store. This supports memory payload consistency in the selected windows. Values of destination registers after arithmetic, masking or sign extension are unavailable.

Raw target = zero-extended bytes from one 1/2/4/8-byte nonbranch integer load with one nonflag/non-IP register destination and no memory write. A source is the most recent instance per static memory PC and direction among the last 64 memory events in the available prefix. Wide events occupy positions but cannot supply data. Strict delayed feedback admits occurrence n for prediction t only when n+delay < t. Each target snapshots its own prediction-time inputs for later training. For each visible pair, count consecutive repetitions of the 64-bit modular target minus source delta over occurrences where that source was seen. Absence does not reset it. Saturate at 255. Choose the largest run of at least 32 with delta within ±4096, newest wins a tie. All maps unlimited. Same-PC and zero offsets are legal under this protocol.

Four 0/4/12/24-bit branch-path contexts supply last-value and stride predictions with inflight occurrence correction. `extra` is the count contributed when neither local mechanism is confident. `fresh` is a diagnostic subset where none of the raw local values, strides, or target-address plus address-value deltas is correct, regardless of confidence. The latter uses the true current effective address and must not be used for causal selection. `replay32.csv` matches all per-program counts for these mechanisms, including separate last, stride and address-value-predictor hits and misses.

At delay 32 the 21M measured macro-instructions contain 3,363,350 targets. The original all-source probe gives **372,416 additional correct and 1,555 additional wrong predictions** (17.734/0.074 per thousand), with 171,782/1,098 fresh. Of all additional correct predictions, 277,163 have zero offset and 187,549 reuse the same address. These categories overlap. 34,160 use the target's own PC. The algorithm performs 160,762,828 pair updates and instantiates up to 645,431 distinct pairs on one program. Prediction coverage is not a hardware result.

## Stronger baselines and timing

The [original gDiff work](https://hzhou.wordpress.ncsu.edu/files/2022/12/isca03.pdf) predicts differences to earlier dynamic positions. [EgDiff](https://doi.org/10.1109/ISCA66397.2026.00053) and [CgDiff](https://doi.org/10.1109/TC.2026.3724502) motivate delayed and contextual global baselines. [Register sharing for equality prediction](https://doi.org/10.1109/MICRO.2016.7783707) is relevant to the zero-offset cases. These papers are not replicated. The comparators below give unlimited, all-position, tip-of-queue or dispatch-relative probes with the same delayed training and run threshold. `replay*.csv` uses only target PC plus memory or load distance, 1–64. `timing.csv` adds all four path contexts at every position. `ranks.csv` additionally gives the competitor positions measured from current dispatch, out to 256 prior memories or loads and 512 prior instructions. Only positions in the same available source window are used. For multiple usable events in a macro the macro-distance predictor takes the newest. Measurements show the *remaining* predictor coverage when all these comparators decline, not the percentage IPC increment over a calibrated hybrid.

| Conditions | Correct extra / ki | Wrong extra / ki | Fresh correct / ki |
|---|---:|---:|---:|
| Local only, fixed lag 32 | 17.734 | .074 | 8.180 |
| + unconditioned global positions | 12.458 | .065 | 5.156 |
| + path-conditioned positions | 6.960 | .060 | 2.794 |
| Path positions, gshare, WB-masked | 4.684 | .056 | 2.031 |
| Path positions, perfect control, WB-masked | 1.968 | .042 | .975 |
| Path positions, TAGE and finite queues, WB-masked | 3.207 | .054 | 1.446 |
| Expanded positions, TAGE and finite queues, WB-masked | 2.413 | .049 | 1.071 |
| Expanded positions, TAGE and finite queues, committed sources | 4.943 | .091 | 1.717 |

These are causal availability screens on a fixed correct-path schedule, not cycle-accurate performance evaluations. Timing uses width six, ROB 320, at most eight issued operations, three loads, two stores and two branches per cycle. In the finite runs IQ/LQ/SQ are 160/128/64. Register dependencies use the supplied source and destination IDs excluding the IP pseudo-register. A load waits for the last older store per overlapping eight-byte word. Program-order cache proxy with load latencies 4/13/42/170 cycles. No actual physical addresses, wrong-path traffic, prefetching or explicit x86 uop cracking. Resolution penalties are injected from either 16K gshare, perfect control, or a [CBP reference TAGE-SC-L](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0) with the branches lane's 64-macro delayed labels. The latter's branch update timing differs from the operand scheduler, and should only be read as a sensitivity. Prediction lookup occurs at fetch+3, eligible sources have finished by lookup−1 and training requires retirement by lookup−1. `masked` checks the last 64 events before dispatch and declines a source whose newest occurrence is unavailable. `fallback` allows an older available occurrence. `place` includes local high-confidence placeholders. `commit` takes the last 64 retired events. A position measured only from a variable commit tail severely weakens the alternative, hence the extra stable dispatch-distance check. The fixed 32-macro lag admits inputs that have yet to execute under the timing proxy.

Under the strongest masked comparison (`ranks.csv`), only 7 of 14 programs have >1 additional correct prediction per thousand. Fresh, genuinely different-PC, nonzero-offset predictions contribute 0.199 correct / 0.0162 wrong per thousand. Only 0.050 correct per thousand overall target a non-L1 hit. A direct consumer is solely waiting on 1.778 of the 2.413 correct predictions per thousand in this schedule. That local slack does not prove global criticality or account for recovery. **Conclusion**: the unlimited prediction opportunity independently reproduces. The distinct contribution of the affine mechanism beyond local, positional and equality reuse is substantially smaller and unresolved.

## Rebuild from this directory

Use zstd development files in `/opt/homebrew` or set the Makefile paths. Keep the adjacent branches-lane sources and point `CBP_SRC` at the pinned CBP repository. The program does not download or publish data.

```sh
make check replay timed control
python3 corpus.py > quality.csv
for d in 32 64 128 256; do python3 replicate.py "$d" > "replay$d.csv"; done
python3 compare.py replay{32,64,128,256}.csv
python3 timings.py 1 01234 > timing.csv
python3 timings.py 0 24 > idealctrl.csv
python3 tage.py finite 124 > tage.csv
EXPANDED_POSITIONS=1 python3 tage.py finite 124 > ranks.csv
python3 timedscore.py timing.csv idealctrl.csv tage.csv ranks.csv
```

`compare.py` reads only the interactions lane's result CSV for cross-checks. `timedscore.py` verifies fixed-delay counts against the independent replication and checks for source availability violations. The control column named `gshare` encodes 0 perfect, 1 gshare, 2 TAGE reference. `early2` and `critical` are local direct-consumer slack proxies. `fresh_global` applies both the oracle local-value filter and the global abstention filter. `affine` adds different PC and nonzero offset to those two filters.
