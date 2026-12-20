# E12 · Branch predictor training on RSD

**After matching training bandwidth and counter freshness, the tagged model takes 4.35% fewer cycles than ten-bit gshare on the five exploratory images and 4.02% fewer on the six additional images.** These are geometric means of paired cycle ratios on one original layout and input per program under RSD's native memory policy. Runs include startup. Both models use current counters and serve at most one training event per cycle. The tagged model retains the provider bank selected at fetch. The size of the advantage depends on the comparator and program.

## Five exploratory images

The geometric mean cycle reductions are 2.57% against six-bit gshare and 1.24% against PC-only. The original unequal comparison against ten-bit gshare gave −5.16% on these same binaries.

| Program | PC-only cycles | Six-bit cycles | Ten-bit cycles | Tagged cycles | Tagged vs ten bits | Direction misses, ten bits → tagged |
|---|---:|---:|---:|---:|---:|---:|
| edn | 172,548 | 172,318 | 172,091 | 172,278 | +0.11% | 715 → 752 |
| matmult-int | 260,722 | 260,696 | 260,694 | 261,151 | +0.18% | 1,330 → 1,347 |
| statemate | 130,637 | 121,927 | 124,750 | 124,341 | −0.33% | 569 → 573 |
| sglib-combined | 331,154 | 370,229 | 396,213 | 331,930 | −16.22% | 10,891 → 7,208 |
| huffbench | 365,671 | 375,530 | 376,585 | 360,008 | −4.40% | 8,770 → 7,651 |

Omitting sglib-combined reduces the geometric mean change against ten-bit gshare from −4.35% to −1.13%. With periodic clearing of memory-dependence entries, the corresponding figures are −4.77% and −1.17%. Despite the small cycle reduction on statemate, the tagged model makes four more conditional direction errors there.

Selecting the best of the three direct predictors separately after seeing each result leaves the tagged model ahead only on huffbench. Its geometric mean cycle count is 0.18% higher than that hindsight comparison. A working selector would need to learn those choices. On sglib-combined the PC-only table also makes fewer conditional direction errors than the tagged model, 7,071 versus 7,208. This evidence weakens an explanation based solely on combining multiple history lengths.

The tiny tagged versus PC-only ranking change on sglib-combined illustrates the limit of raw direction comparisons. With periodic memory clearing, tagged takes 329,859 cycles versus 330,312 for PC-only, even though it makes 7,100 conditional errors against 7,048. The gaps change from +0.234% under native learning to −0.137% with clearing.

## Six additional images

The tagged model uses fewer cycles than ten-bit gshare on four of six [preselected programs](../holdout/SELECTION.md). The geometric mean changes by −4.02%, with a range of −5.04% to −1.92% when omitting any one program. Compared with each of the other fixed direct models, the geometric means are −5.88% against six-bit gshare and −10.66% against PC-only. PC-only is especially slow on depthconv and ud.

| Program | PC-only cycles | Six-bit cycles | Ten-bit cycles | Tagged cycles | Tagged vs ten bits | Direction misses, ten bits → tagged |
|---|---:|---:|---:|---:|---:|---:|
| depthconv | 86,601 | 65,563 | 65,269 | 65,528 | +0.40% | 79 → 81 |
| ud | 211,181 | 184,476 | 149,743 | 148,949 | −0.53% | 2,127 → 2,107 |
| tarfind | 295,496 | 294,725 | 296,669 | 295,137 | −0.52% | 514 → 423 |
| slre | 188,830 | 199,641 | 206,789 | 178,077 | −13.88% | 3,263 → 1,884 |
| nsichneu | 999,219 | 999,557 | 999,258 | 1,011,280 | +1.20% | 3,604 → 5,429 |
| picojpeg | 489,327 | 512,908 | 541,669 | 488,966 | −9.73% | 4,801 → 3,400 |

Only slre clears a 1% cycle reduction against every direct model. Among these six programs the tagged model beats the fastest direct model chosen in hindsight three times. Its geometric mean change is −0.79%, or +0.23% when omitting slre. The contrasting regressions of different direct predictors are consistent with the value of adapting to the workload. They do not establish that tags or several histories are necessary.

With periodic memory clearing the tagged model beats ten-bit gshare in three of six programs, with a geometric mean cycle change of −3.83% and a leave-one-out range of −4.81% to −2.16%. Clearing reverses the small tarfind advantage. Tagged uses 0.516% fewer cycles under native learning and 0.056% more with clearing, while its retired conditional direction errors remain lower in both runs.

On picojpeg the tagged model beats PC-only by 361 cycles (0.074%). The larger advantage against ten-bit gshare coincides with reductions in both retired conditional errors and retired jump errors (2,021 to 841), plus a decline in instruction-cache miss events (5,893 to 4,168). The retired jump count excludes the terminal self-jump. The full-core cycle difference cannot be assigned to conditional history alone.

## What each control changed

- **Counter freshness.** On sglib-combined, replacing the fetch-time counter with the value at service reduced ten-bit gshare from 405,887 to 396,213 cycles under RSD's original queue arbitration. Only 57 of 62,570 writes in the original run would have produced a different two-bit value using the current counter. Of those, 32 change the direction bit. Rerunning with fresh counters reduces retired conditional errors by 479. The changed trajectory includes further changes in speculative traffic and memory recoveries, so the 32 discrepancies do not map one-to-one to the error reduction.
- **Update bandwidth.** Switching from one queued event to two immediate lane-ordered events with fresh counters changes ten-bit gshare by only +19 cycles on sglib-combined and zero on the other four. For six-bit gshare the same change costs 3,712 cycles on sglib-combined. Queue priority and update latency change together.
- **Provider identity.** Among queued tagged runs, selecting the original fetch provider instead of repeating the lookup at service saves 387 cycles on sglib-combined, costs 1,730 on huffbench and leaves the others unchanged. In these two saved-provider runs the original bank no longer held a matching tag in 27 and 8 cases respectively, so those requests were skipped.

## Scope and evidence

[Original runs](summary.csv) · [Original analysis](analysis.txt) · [Additional runs](holdout.csv) · [Additional analysis](held-results.txt)

All 166 simulations matched the corresponding image digest, final integer registers, goal PC and independent instruction and branch counts. Forty controls reproduced archived metrics. No unmatched branch retirements, queue overflows or pending updates were observed. Peak queue depth was 4 of 32. These checks cover the tested binaries and allow speculative training.

[Methods and reproduction](METHODS.md) explain service codes, instruction boundaries and the limits of the comparison. The tables have the same nominal number of state bits, but an update event can touch multiple tagged banks. There is no matched physical port, latency or clock-frequency result. These are simulation sensitivity tests, with no demonstrated new predictor or cross-core result.
