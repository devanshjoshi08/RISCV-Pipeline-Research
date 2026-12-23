# B22 folded histories and exact update service

Checkpoint at 11:08 UTC, 23 Dec 2026. Preliminary functional and traffic study. All commands run in this directory. The target is the [pinned CBP-NG Seznec predictor](https://github.com/AmpereComputing/cbp-ng/blob/2c5284ee1b3e1909d8de6808a0b809d44f6401e2/seznec_cbp2025.h) with explicit unsigned 64-bit GH and masks. Rebuilds retain its license in temp/. Raw, shifted or grouped history below refers only to the 84 TAGE folds of 28 history lengths. PC, path, RNG, loop, SC, target, FTQ sequencing and register state still need service.

[BADGR](https://pharm.ece.wisc.edu/papers/badgr_iccd16.pdf) addresses outgoing taps and identifies full checkpoint pressure. [US20230315475A1](https://patents.google.com/patent/US20230315475A1/en) discusses folded index snapshots and tag recomputation. [XiangShan](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/history/phr/Phr.scala#L216-L223) reconstructs from retained path history. See ../literature/fold.md and ../literature/steering for the separate shorter, overlapping path geometry.

## Data and reconstruction

One predicted control inserts an ordered 5-bit symbol x. For length L in symbols and width w, rotation R operates within w bits. The next fold is R^5 F XOR x[t] XOR R^(5L) x[t−L]. Any d≤K advances from an anchor therefore use one rotated anchor, the d incoming symbols and the d departing symbols per length. Corrected advance at lane K−1 needs all K outgoing symbols. Retain a raw ring long enough for all live states and the oldest anchor. Short lengths need no anchor if their whole raw suffix already occurs among supplies to the forward tap network.

```sh
python3 residue.py && python3 residue_min.py
python3 residue_cost.py && python3 residue_buffers.py
nice -n 10 python3 residue_run.py && nice -n 10 python3 residue_check.py
cmp residue_case.csv residue_check_case.csv
cmp residue_trace.csv residue_check_trace.csv
nice -n 10 bash theater.sh
```

* An isolated group of K pre-update snapshots has rank 5(K−1)+Σ min(5g,48+5(K−1)) over GF(2), where g are gaps between successive lengths starting at zero. Consecutive snapshots expose the shared inputs and departing bits. Differencing length prefixes isolates independent bands. The three widths (23,13,14) have two common parity constraints and span 48 consecutive raw positions. The absolute rank includes no side information. K=8 gives 1,355 bits for 11,200 outputs. The joint rank over 128 states is 4,529. The latter precludes claiming independent rows are globally optimal.
* residue_min.py checks every input basis vector. K=8 packs 98 raw symbols, ten 48-bit anchors and seven sets of 11 taps, plus 570 bits of advance padding across 17 independent rows. This gives 23,605 bits for prestate, **plus** the raw stream used in subsequent actions. The eighth expiry needs a fresh raw read or 850 additional bits. An earlier 1,385-bit construction passed 2,668,176 sampled fold checks on seven existing traces and 7,941,696 synthetic checks. A failed early harness attempted rollback before the retired frontier. The fixed harness keeps the frontier monotone.
* theater.hh supplies aligned words shared by ordinary updates, arbitrary restoration and ordered retirement. One partial word bypasses stale lanes. Wrong suffixes stay physically dirty until overwritten. Independent modulo counters for ring and anchors are required at K=8. All 3 geometries in theater_alt.csv match upstream on 100k synthetic predictions, 77,992 overwritten records, 129 redirects at full distance and 27,306,468 fold comparisons **each**. These tests check values and wrap only.

## Service and cost controls

```sh
nice -n 10 python3 traffic_v2.py && python3 traffic_report.py traffic_v2.csv
nice -n 10 python3 resolution.py && python3 resolution_report.py
nice -n 10 python3 bound.py && python3 bound_report.py
nice -n 10 python3 latency.py && python3 latency_report.py
python3 residue_compare.py
```

Q=128. The aligned word contains K symbols. Store the ten, seven or four longest anchors in 17, nine or five rows. The 8-event case needs 32 distinct raw words at 32 offsets. The only non-coaccessed distance on a 142-word ring is 71. This proves exactly 71 two-word banks suffice and are required for one arbitrary cold frame with fixed unreplicated single-read banks. For K16 and K32 the selected 72- and 40-word rings each require one bank per word. No simultaneous arbitrary reads follow from this property.

| K | Ring + anchors, bits | Plus staged forward and ordered trainer | With 4-frame resolve cache instead | Cold word + anchor read, bits | Constructive cold MUX2 / XOR2 / depth |
|---|---:|---:|---:|---:|---|
| 8 | 14,180 | 19,480 | 22,216 | 1,780 | 29,750 / 4,318 / 17 |
| 16 | 8,910 | 15,970 | 19,202 | 2,350 | 36,275 / 6,642 / 17 |
| 32 | 7,400 | 16,750 | 20,858 | 3,080 | 38,475 / 9,109 / 18 |

Raw-only physical circular recompute (5,640 bits) gives 58,155 MUX2, 16,909 XOR2, depth 20. A direct sparse cyclic K16 comparator with unaligned ages gives 38,965 MUX2 and depth 17, while the more optimistic relative-age layout gives 17,855 and depth 13 before accounting for alignment maintenance. Full snapshots require 179,200 bits plus ongoing raw taps but simpler reads. The networks omit wire, control, latency of registers and corrected forward rolling. Storage accounting excludes common live folds, queue control and pipeline registers. A multi-lane data path costs additional projection logic.

* traffic_v2 replays seven known NG prediction streams, 2,404,981 measured control events, 68,671 misses. One event per step, one shared group transaction per step. W=32 synthetic younger steps, lag=64, Q=128. Assume 2-cycle fills and 1-cycle decode, two hidden steps. K8 adds 68,671 steps to 4,808,466 ideal, all from cold restores. Unlike traffic.py, the model cancels just-completed squashed writes, removing 8,624 spurious deferrals, and reuses safe prefetch data. Extra trainer-to-restore forwarding including its anchor covers 31,937 misses at W32 but only 856 at W8. K16 uses 120b forward prefetch and 26.8b writes per issued event. One ordinary scalar prediction consumes 140 raw outgoing bits.
* latency.cc instead replays reached PIP conditional executions in actual resolution order from eight fixed-width CBP windows (SHA manifest ../audit/stream_hashes.csv). These are demand timestamps, not NG predictions. Correct path only. Four prefix decode lanes, two distinct frame reads, four cached frames, lookahead of eight already arrived requests, one fill per cycle except a reserved cycle in four, two-cycle fills. K8 issues independent reads on 24.64%, mean wait 2.47 cycles over all 2,135,468 requests and 1.09 on 48,370 misses, peak pending 236 vs 74 for same-width ideal snapshots. K16 gives 10.65%, 0.78 and 0.42 cycles, peak 104. One lane alone backlogs over 12k on web_2_0. For 4.74% at execution a reached conditional at least 128 controls ahead is already fetched. A real 128-slot cap would change these schedules. Bound and resolution probes intentionally allow more same-cycle hits and pending service.

## Exact metadata competitor

```sh
nice -n 10 python3 metadata.py && python3 metadata_report.py
```

NG calls predict_using_given_hist again during training, using prediction-time history and update-time counters. Save provider and alternate bank + effective 11-bit slot each, 14-bit tag 4 for RNG, and a dirty bit set on every intervening installation. Total 47b per live conditional, 6,016b at Q=128. Recompute physical bank from PC and low path bits. If clean, the two hits remain valid. Read current counters and base. If both tagged counters are weak a lower nonweak hit may be needed. Fall back to full history on that ambiguity, on dirty state, or if an allocation actually needs all destinations. All modes still require SC inputs and updates.

On seven delayed-64 traces draining earlier updates at prediction misses, 119,774/1,805,496 training requests need full history (6.63%). Counting misprediction recovery as well gives 7.32% if the two consumers share a frame. Fixed 64 and 256 lags without miss draining increase training requests to 22.01% and 44.53%. Prediction sequences and update summaries match paired full NG in 21 cases. The first smoke test mismatched stock after narrowing the PC before physical bank modulo 28. Restored 64-bit PC before all recorded runs and checked full stock digests. The compact screen still requires selective counter ports, broadcast dirty tracking and late fallback service.

These are exact-value tests and pressure models. No throughput, timing closure, energy or publication claim follows yet.

## Training pressure follow-up at 11:19 UTC

```sh
nice -n 10 python3 ticket_pressure.py && python3 ticket_report.py
nice -n 10 python3 freshness.py && python3 freshness_report.py
nice -n 10 python3 fresh_keys.py && python3 fresh_keys_report.py
nice -n 10 python3 fresh_effect.py
```

The pressure harness issues one correct-path control per step and pauses to NG miss resolution. Conditional latency comes from PIP execute minus fetch, clamped to at least one. No feedback into those labels. Training is either ordered at one per step (style 0), at resolve time with unlimited same-step callbacks (1), or at fixed 64 steps ordered (2). A Q-control cap applies to age since the oldest pending event. The same 8 windows supply 2,135,468 measured training events for each schedule.

The extra bit flags any match below alternate or a second matching way there. When absent, doubly weak hits need no search for a stronger lower match. A swap of ordered bank IDs could encode that bit. Ordered dirty flags can use a single count of outstanding dirty records. The 14-bit RNG tag could alternatively be regenerated from a rolling 45-bit history plus existing path history in order. Candidate signatures of r bits per physical bank allow filtering installation broadcasts. They conservatively trigger on a match of the XOR-mixed canonical unskewed index and tag, or any overwrite of either saved position. Moves between ways issue separate broadcasts. Forty schedule/window pairs have matching repeated full vs dirty vs 4-bit signature prediction and table digests.

| Q128 schedule | Global dirty full service | Four bits ×28 | 24 bits ×28 shadow | Approximate owner guard |
|---|---:|---:|---:|---:|
| Ordered | 27.31% | 11.82% | 3.16% | 3.17% |
| Resolve | 9.66% | 5.04% | 3.17% | 3.17% |
| Fixed | 7.16% | 4.19% | 3.18% | 3.17% |

Checking only saved owners with 28 extra tag bits overlooks new matching entries. In full ordered and resolve traces this hides 226 and 235 cases, respectively. fresh_effect.csv includes lower HC provider identity and alternate confidence omitted by the first bindiff diagnostic. It revises affected comparisons from 202/164 to 220/233. With native RNG approximate owner checks save 170/123 errors vs fresh full. Two alternative event/site/lane random policies give 0/+171 ordered and −163/−40 at resolve. Dropping the ownership check yields mixed signs and risks training wrong tags. This fails to demonstrate an accuracy case for exact replay. [XiangShan TAGE](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/frontend/bpu/tage/Tage.scala#L231-L252) already uses selective rereads. Exact NG evaluation is one sensitivity. Large mandatory reread demand is unsupported.
