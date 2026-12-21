# Independent referee notes

**Retain the exact decoder and collision results. Withhold a general prediction or deployment claim.** The best evidence concerns required state, where information is lost, and a narrowly defined repair of one fold. Program evidence reverses between the two RSD cohorts. The repeated-pattern idea itself has close precedents.

## Mathematical checks

* The [157 bound](../theory/README.md) survives for a nonempty set with unique continuations at K and the stated zero reset. Under literal K alone only matching classes necessarily fill. At W=4, K=2, P={1}, C=5, twelve codes suffice. If uniqueness starts at M, count matching M-bit words. For 11 and 13 the counts at 22 and 29 are 10,236 and 10,238. The reported caps 93 and 156 under their respective contracts follow.
* The [finite-prefix extension](finite.md) reproduces cap 142 for P2 and gives cap 147 for divisors of 12. Conflicting continuations add cold states even at lengths ≥ M. [Tests](classes.txt) also reproduce seed-dependent online minima via full future outputs for every Boolean rule of width 1–3 on selected cap assignments.
* [Boundary tests](width.cpp) pass 494,760 sampled transitions across widths 2–31, including zero-width age fields, period equal to K, and the largest cap. The original full-width [C++ verifier](../theory/verify.cpp) checks both updates for every code, while direct length checks on nonmatches are limited to small widths. The [SAT proof](../theory/invariant.sv) checks an encoding transition and recent-bit recovery. It does not certify the pipeline's choice of events. I inspected these proofs without repeating the billion-state runs.
* The [longest-bank criterion](readout.md) proves minimum changes of five linear columns or six one-hot columns. The original five rewires fail at n=93. Two corrected variants pass all 372,764 same-phase pairs. All variants still admit cross-phase collisions.

## Saved history versus retirement

[histories.py](histories.py) pairs retired SITE records by ordinal, checks image digests, PC, direction and score totals, and compares each saved word to the preceding zero-padded **retired** conditional stream. The [26 development programs](development.csv) use raw from guarded E29 and P12 from the fresh RTL replay. The [11 new programs](histories.csv) use fresh RTL for both.

| Cohort | Retired pairs | Raw 29 differs from retirement | P12 decoded 29 differs from retirement | Raw 29 differs from P12 decoded 29 |
|---|---:|---:|---:|---:|
| Development | 1,621,166 | 786,638 | 758,479 | 293,971 |
| New | 1,694,191 | 1,454,184 | 1,452,394 | 420,839 |

The pinned RSD [BTB](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/FetchUnit/BTB.sv#L129-L145) allocates on taken outcomes. [Gshare](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/FetchUnit/Gshare.sv#L136-L165) saves the same starting history in both lanes and advances only on eligible BTB-hit conditionals. [Redirects](https://github.com/rsd-devel/rsd/blob/3ac575a1b997d826173ef9e7c890a5a1a1a94f32/Processor/Src/FetchUnit/Gshare.sv#L208-L217) can replace speculative updates. The [guard](../../e27/patch.py) also suppresses a second lane after a taken jump. These differences refute a stronger retired-history interpretation. The records alone cannot assign each mismatch to a cause.

At fixed PC, the three short [index/tag pairs](../../e24/Table.sv) jointly distinguish the low 12 bits. The longest pair distinguishes exactly its 14-bit fold. Of 505,414 changed words in the new cohort, 504,589 differ in the longest key and 505,331 differ in any key.

| P12 minus raw direction misses | All keys equal | Only longest differs | At least one short key differs | Total |
|---|---:|---:|---:|---:|
| Development | +49 | −4,106 | +54 | −4,003 |
| New | +191 | −217 | +309 | +283 |

These keys are functions of the saved words. They do not establish which bank supplied the prediction or whether the BTB admitted its use. Histories and table contents can diverge between arms, so this partition gives no causal credit.

On the [57 new x86 regions](../regions/summary.csv), P12 saves 4,605 misses at 4,096 bits with immediate updates, with program wins/ties/losses of 8/2/6. The marker alone saves 2,715. The full union saves 6,903, yet at 16,192 bits it saves 3,851 against P12's 4,222. Multiple regions of 16 known programs and a correct-path training schedule limit inference. The [timing model](../../e28/study.cpp) delays table training while giving the loop control immediate feedback.

See the [independent shadow audit](shadow.md) for the sign reversal between fixed trajectories and independently steering runs.

## Controlled RSD follow-up

[calibration.py](calibration.py) generates the expected ROM bytes from an independent machine-word template, derives the register state and dynamic work count, and checks the archived image digests, registers, retirement counters and cycles on all 60 [controlled runs](../in_core/patterns.csv) and 24 [RTL replays](../in_core/rtl_patterns.csv). Each execution takes 17 instructions per conditional plus one per fall-through, 18 fixed instructions including the goal, and one or two to materialize the expected checksum. The first attempt at a fixed branch PC needed explicit two-instruction loading of the iteration count. The corrected binaries all place the branch at 0x103c. The 12 off-by-one perturbations run in the reference interpreter. The RSD grid covers the valid images.

Every recorded conditional PC and outcome in both RTL arms matches the intended episode. [calibration.csv](calibration.csv) separately compares each saved pre-event word with the word reconstructed from the retired sequence, including the cold first episode. The final two columns exclude the first episode and count collisions of the exit with an earlier same-phase prediction in the same episode. [witnesses.txt](witnesses.txt) uses zero-based offsets.

* At n=119, P12 reduces misses on periods 1, 2, 3, 4 and 6 and ties on 5. On period 12, misses rise from 63 to 318 and cycles from 59,589 to 64,790. P12 misses offsets 36, 48, 60, 96, 108 and 119 in every episode, despite no observed same-phase exit key collision. Four pairs of opposite body outcomes share a longest key in 47 episodes each. Offset 36 and the exit share the longest row under distinct tags in 47 episodes. These are interference opportunities. Provider choice is unobserved.
* At period 1 and n=93 or 156, P12 misses every exit. At n=157, only four exits miss. Yet in the second episode offsets 156 and 157 both receive the saturated word despite opposite labels. No hash of those saved words at fixed PC can separate the two. At period 2 and n=239, P12 has 102 misses against raw's 57. Period 4 at n=19 ties.

## Priority and transfer

[US7428632B2](https://patents.google.com/patent/US7428632B2/en) detects and compresses repetitions beyond the ordinary history for an auxiliary prediction. [Neuro-PPM](https://jilp.org/vol9/v9paper8.pdf) uses run-length histories. [Seznec, CBP 2025, §3.1.2](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final37-Seznec.pdf#page=3) indexes separate components by region-based iteration counts. These preclude broad priority claims about patterns, counts or compression. The [2026 program](https://cbp-ng.bpchamp.com/program) and [earlier source review](../theory/prior.md) provide further comparators. I found no evidence establishing priority for the exact combined decoder contract.

[BOOM](https://docs.boom-core.org/en/latest/sections/branch-prediction/backing-predictor.html) documents periodic aliasing and packet-based history. [XiangShan](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/frontend/BPU/TAGE-SC/) maintains folded copies for timing. For a linear fold F, an incremental shift implementation on encoded E needs a correction F(E′ XOR shift(E,y)) in addition to the ordinary shift-and-evict update. For P12 on a one followed by 22 zeros, the 22nd zero makes a short marker, flipping bit 29 relative to a raw shift. The 14-bit fold needs an extra e_1 on that event. The compact direct fold avoids that assumption. Transferring the design to incremental folds requires new timing and checkpoint checks.

## Reproduction

Run from this directory with Python 3.10+ and a C++17 compiler with undefined-behavior sanitizer support. The checks run serially.

```sh
python3 -B classes.py | cmp - classes.txt
python3 -B native.py | cmp - native.txt
python3 -B histories.py | cmp - histories.csv
python3 -B histories.py --dev | cmp - development.csv
python3 -B calibration.py | cmp - calibration.csv
python3 -B calibration.py --witnesses | cmp - witnesses.txt
python3 -B shadow.py | cmp - shadow.txt
```

For a byte-level check of all 24 ordinary and perturbed reference images and their traces, pass the output directory of [prepare.py](../in_core/prepare.py) as the sole argument to calibration.py. That optional rebuild needs the RISC-V cross toolchain and a C compiler.
