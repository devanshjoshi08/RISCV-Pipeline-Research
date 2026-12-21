# Transfer failure audit

Post hoc diagnosis of the two fixed cohorts. No new simulations or policy selection. The unit is a conditional miss with at least 32 ticks from fetch to execution after 400,000 warmup instructions per window. Training includes warmup. At each branch PC only the latest expensive miss with execution **strictly before** the current fetch supplies a label. A missing label from that miss supersedes any earlier label.

**The previous expensive miss can have no slow load.** Merge can propagate a load identity only if that load had service above four ticks and its advantage survives intervening operands. Longest selects a load even when all services were short. A costly branch and a long individual load service are different events. In reserved FP both selectors score all 922,887 available ticks given the current instance. On transfer, merge scores 325,141 and longest 560,629. Of 7,594 missing merge labels, six lack a completed precedent. In the other 7,588 the previous latest-input path had loads but all services were at most four ticks. Longest gains 235,488 ticks on exactly those events, equal to its whole FP margin. Even transferring the recorded single-load oracle label yields 325,141 ticks here ([summary](../reserved/credit_summary.csv)). Better same-instance selection alone need not preserve any identity through a zero-gain occurrence.

Across reserved windows merge scores 1,454,488 of 1,489,990 best single-load ticks on the current instance, then 622,783 using the prior PC. The [ledger](ledger.csv) partitions all 20,889 events. Loss is relative to the best single-load score in the current instance.

| Merge label status | Events | Lost ticks |
|---|---:|---:|
| No eligible previous miss | 212 | 24,389 |
| Previous path lacked late loads | 61 | 26 |
| Previous path had only short services | 9,206 | 544,114 |
| Label present but absent from current path | 3,267 | 150,908 |
| Same dynamic load as direct selection | 4,696 | 9,432 |
| Other instance reaches best, including zero ties | 2,238 | 0 |
| Other instance gives partial benefit | 520 | 54,980 |
| Other instance useless despite positive best | 689 | 83,358 |

On 87 events the prior merge PC occurs more than once on the current path. Picking the best matching occurrence in hindsight could recover only 3,523 ticks across 35 events. No such ambiguity occurred in reserved FP. The ledger's paired_delta is merge minus longest on that row's events, partitioned separately under each policy. Sum one policy only. The all-short merge stratum contributes −239,336, the others together +2,069. Pilot also loses 22,543 on all-short predecessors, offset largely by +60,889 on retained identities. Pilot additionally has 259 missing labels despite a service above four ticks (gain_clipped).

[Whole-category exclusions](leaveout.csv) pool ticks and remove both pilot members together. Over longest, pilot wins 2/6 categories and +1.1479 percentage points of total expensive-miss ticks. Every exclusion remains positive (+0.5235 to +1.5763). Reserved wins 1/6 and loses 9.2157 points. Every exclusion remains negative (−13.3196 to −0.1551), though removing FP leaves only −1,779 ticks. Against terminal, removing FP reverses the reserved result from −5.3400 to +9.2333 points. These are concentration checks within the observed windows.

## Reproduction

Run in this directory with Python 3.10+ and assertions enabled.

```sh
python3 -B verify.py
python3 -B collect.py /tmp/tc-slices.EDxG2BWK
```

The first check uses archived observations and labels, compares both selectors per event, reconciles credit.csv and selected summary totals, and reproduces both tables. The optional second check needs the 18 original timing bins and C++17. It checks each pinned input digest and regenerates labels independently of token.cc with shared timing and cone definitions. Each labels row gives sequence index, merge reason, current late path load count, then for merge and longest in turn the direct score, trained flag, found flag, transferred score, same-instance flag, number of matching instances and maximum matching score. Reasons 0 through 4 denote unseen, no_path_load, all_short, gain_clipped and trained.

The [cone model](../leverage/cone.hpp) holds observed ready-to-issue waits fixed and shortens a selected load's completion where possible to four ticks after the later of issue and fetch of the branch plus four. Paths follow latest register inputs. Timing sensitivity here does not establish implementability, speedup, memory ordering effects or generalization.
