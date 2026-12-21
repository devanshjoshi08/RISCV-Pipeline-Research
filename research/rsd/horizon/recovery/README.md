# Can the last replay cycle prepare the first rename tags?

**Stop the one-cycle preselection proposal on this evidence.** The first cohort fails both parts of the [predeclared screen](PLAN.md) even before considering implementation cost. The second narrowly passes. These are opportunities visible on one trajectory. No instruction advanced and no cycle saving was measured.

## Observation

In [SoomRV's ROB](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/ROB.sv#L153-L204), a selected redirect starts a walk from the current ROB base through the redirecting instruction. Each replay beat reconstructs up to four entries. [Rename](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/Rename.sv#L78-L112) stalls on replay with valid inputs, and can independently stall for missing physical register tags. [TagBuffer](https://github.com/mathis-s/SoomRV/blob/e680967754fc79d727e9919011e5cdcaee2cdb25/src/TagBuffer.sv#L44-L111) clears the four candidate output slots at redirect. During recovery its priority encoder sees a free set still being reconstructed. TagBuffer defers filling the output slots through the last replay beat.

A possible change would capture candidate IDs on the final replay beat, invalidate any consumed by that beat's own physical destinations and cancel on another redirect. Recovery must remain atomic across rename maps, register ownership and issue. Advancing tag availability alone cannot help a cycle with no decoded demand. The narrow test asks how often the existing encoder already proposes the right IDs a cycle early.

## Experiment and result

[The driver](run.py) relinks only a C++ observer against the previously built matched model. The existing RTL, predictor and two instruction-level checks remain active. All 17 exposed programs use the exit-only baseline and window 0. After deleting the recovery record and the two extra configuration lines, logs match their [nine](../../tc/second/validation/guard.tar.xz) and [eight](../../tc/second/blind/guard.tar.xz) archived counterparts byte-for-byte, including every site, override and aggregate. This experiment does not use predictor service latency as a surrogate for branch resolution.

| Measured quantity | Nine | Eight |
|---|---:|---:|
| Simulated cycles | 2,483,555 | 3,282,648 |
| Selected conditional redirects | 23,819 | 49,114 |
| Superseded before the first non-replay observation | 1,638 | 4,800 |
| Replay cycles attributed to these redirects | 53,945 | 125,371 |
| Replay cycles with enabled decode demand and no issue-port stall | 4,305 | 15,479 |
| First post-replay cycles with that demand | 1,406 | 5,691 |
| Of those, missing a needed tag | 994 | 4,063 |
| Needed candidates stable across final replay | 873 | 3,386 |
| Same bundle accepted one cycle later with those tags | 872 | 3,385 |
| Of those, all four candidates stable | 821 | 3,181 |
| Strict events per 1,000 cycles | 0.351 | 1.031 |
| Programs reaching 1 per 1,000 | 1/9 | 5/8 |
| Aggregate per 1,000 after any single omission | 0.080–0.446 | 0.600–1.211 |

The nine cannot reach the screen even counting **all** first-post-replay missing tags (0.400 per thousand cycles). Heatshrink supplies 697 of its 872 strict events. In the eight, fix16 supplies 1,781 of 3,385. Requiring all four IDs to remain available lowers the eight to 0.969 per thousand. The observations are counts of candidate one-cycle switches. They are neither a bound on general recovery speedup nor independent samples.

[The observer](sample.hpp) samples settled falling-edge state through the penultimate cycle. It checks the rename stall equation against the actual output on every sample. The selected redirect uses BranchProv.taken and FlushCause 1 or 2, independently checking total redirects and memory and ordering causes against the existing DPI callback. The binary layout is pinned to the generated model. The monitor counts a superseding redirect immediately and attributes no further beats to the prior episode. Overlapping wrong-path redirects are possible, so selected redirects can exceed retired direction errors. For example sqlend has 5,755 selected conditional redirects and 997 retired direction errors.

In [trials.csv](trials.csv), `replay` excludes redirect cycles. `exposed` counts its cycles with frontendEn, a valid decode lane and no rename port stall. `episodes` counts episodes exhibiting any such cycle. `post` applies the same demand test only to the first non-redirect cycle immediately after replay. `missing` requires the unmodified allocator to lack at least one needed tag. `stable` additionally requires all needed positions to have identical valid priority-encoder candidates before and after the last replay edge, still free. `strict` additionally checks that the same four complete input lanes are accepted next cycle and each needed tag matches the prior proposal. `all_four` strengthens stability to all four slots.

The broader replay overlap is concentrated too. Heatshrink supplies 3,166 of 4,305 exposed cycles and fix16 supplies 11,952 of 15,479. These cycles may also lack tags. The same bundle can wait for multiple beats or later be squashed. A different proposal to shorten the walk would need retirement-linked demand, validation of nested redirects, tag uniqueness, forwarding and critical path, then a new full-core intervention. Removing a stall in the observed trajectory can change everything downstream.

## Prior work and scope

[Yang and Zhang, ICSICT 2024](https://ieeexplore.ieee.org/abstract/document/10831108) already propose faster register-alias-table recovery by marking the ROB. [XiangShan's rename documentation](https://docs.xiangshan.cc/projects/design/en/kunminghu-v2r2a/backend/CtrlBlock/Rename/) describes suspending allocation, restoring free-list pointers, re-renaming and coordinated snapshots. These directly limit a broad recovery claim. [Pepi et al., ISPASS 2026](https://webs.um.es/aros/papers/pdfs/cpepi-ispass26.pdf) discuss how wrong-path execution changes machine state and why correct-path traces alone are insufficient. The specific diagnostic here separates walk time from a potential final tag-refill delay. This limited comparison establishes no priority.

## Reproduction

From the repository root, run `python3 -B horizon/recovery/check.py` to check archived denominators, event nesting, rates, omission sensitivity and the decision. This offline check cannot recover internal waveforms. Re-observation requires the [matched model](../../tc/cross/window/build.sh), tested with Verilator 5.052, and the [newapps](../../tc/second/newapps/README.md) and [finalapps](../../tc/second/finalapps/README.md) batch directories containing checked hex and trace files. Supply absolute paths to the matched model root and the two batches. The build must retain its generated headers and objects. The wrapper checks source and input hashes, uses a temporary directory, schedules a single simulator thread and pauses periodically.

```sh
set -eo pipefail
python3 -B horizon/recovery/run.py "$MATCHED" "$NEW_BATCH" "$FINAL_BATCH" | cmp - horizon/recovery/trials.csv
```
