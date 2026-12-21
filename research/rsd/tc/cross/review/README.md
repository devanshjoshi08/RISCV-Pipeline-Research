# Independent review of delayed provider training

Run `python3 -B tc/cross/review/check.py` from the repository root with assertions enabled. This offline check reads both versions' provider digests, the corrected provider captures, the previous exit-only controls and native retirement summaries, all 124 tag-guard jobs, the 61 first-event jobs and four tracked replays. It imports no study parser. It recomputes keys for changed requests, mismatches and the entire tagged rectpack stream. It checks the headline classifications, control identities, retired counts and per-site outcomes, paired cycle means, omission ranges and error totals. It does not independently reconstruct unlogged internal state or all diagnostic category fields.

## Frequency and controls

Of 12,184,389 served training requests across both modes on the 62 exposed inputs, 7,742,860 selected a tagged bank. In 35 of 124 controls service fell one request short of retired conditionals at cutoff. The monitor reported no FIFO drops. Use the service count for training rates. The order-restored captures hash to both recorded versions after removing the new diagnostic lines for the earlier version. Removing passive instrumentation reproduces each earlier control.

There were **234 current-tag mismatches** (0.00302% of tagged requests), comprising 213 replacements with unchanged requested key and 21 changed keys without replacement of the original row. Another 190 intervening replacements retained matching tags. A tag check misses those. The changed-key category compares saved lookup and reconstructed training history. It does not diagnose a faulty rollback. An allocator's identity also need not identify the last counter writer.

All 55 first-event treatments match the earliest mismatch in their controls. The 69 untouched cases reproduce the controls under the all-event guard and are reused for first-only comparisons. Of the 55, 25 changed cycle count, 27 changed total errors and 32 matched all-event retirement, site and aggregate records. The six additional mask controls cover one selected program in two modes.

## What changed in rectpack

Both modes first read bank 3, row 191, tag 419 for halfword fetch address 2960. An allocation for address 3306 changes the row to tag 185 two cycles later. After another 20 cycles the first request trains tag 419 with an unchanged history and a correctly predicted N. The incumbent is weak N. The request has usefulness-write disabled, so the usefulness-only mask is a negative control. Suppressing the counter alone reproduces the combined mask in each mode. Both reproduce the all-event result including override records once instrumentation lines are removed. The literal first-only run still sees two later mismatches. Matching outputs cannot certify identical hidden state.

The unguarded write leaves 00 versus 01 two ticks after service. A T update at +88 leaves 01 versus 10 at +90. A changed bank bit at +147 misses its tag. The first differing selected TAGE vote comes later.

| History | Stale service | First changed TAGE vote | Baseline service of that vote | Δ cycles | Δ retired errors |
|---|---:|---:|---:|---:|---:|
| Raw | 32,098 | 32,542 | 32,565 | −2,154 | −138 |
| Literal | 32,039 | 32,465 | 32,488 | +1,257 | +83 |

The baseline provider record joins this first changed lookup to a regular, matching-offset prediction, N with no override, actual T. Its fetch address is 3306, offset 3, byte instruction PC 6612. The owner agrees in address, offset and all 16 relevant history bits. This is a row conflict between **distinct tags** followed by delayed credit to the replacement. Neither a false tag hit nor a changed training key is required. The replay shows a raw TAGE switch to T and a simultaneous change of the next lookup key. It lacks a second per-event delivered-direction record for that counterfactual. Separate recovery penalties and individual downstream causes cannot be identified from these logs.

Despite this common first switch, total errors at PC 6612 move by −24 and +27 respectively. PC 5928, the stale request's branch, contributes +3 and −8. Other sites contribute −117 and +64. Thus a one-request perturbation suffices for the two modeled trajectories to diverge and reverse their ordering. It does not license charging every later miss to a single lookup in isolation.

## Sensitivity and precedent

Literal minus raw moves from −1,226 to +2,185 cycles on rectpack. The eight-input geometric cycle change moves from −0.0211548% to +0.0858146% for first-only and +0.0843150% for the full guard. Excluding rectpack gives +0.0197166%, +0.0197166% and +0.0180039%. Selection followed exposure to the all-event result. These deterministic treatments supply a within-run mechanism, with no independent sample for a significance or general speedup claim. Timing cost is unmeasured. [Seznec's ISL-TAGE, §5](https://jilp.org/jwac-2/program/cbp3_03_seznec.pdf#page=3) already addresses delayed credit and provider recomputation. [The earlier implementation audit](../audit/README.md) gives further precedents. The evidence here localizes a specific sensitivity on this implementation.

## Periodic witness audit

[verify.py](../cycles/verify.py) correctly closes the periodic history and all encountered counter states. For W,H ≥ 2 and m ≥ 0 only x=0 sees any T. Each block contributes N^(W+k) T to the pooled zero key, attracting state 1 at block boundaries. The equal child sees (NT)^m T^H N^H T per period. Starting at z, the pairs leave z' = max(1,z) for m>0 or z otherwise. The remainder maps it to min(H,z'+1), attracting H. At H each pair misses twice, the T run saturates, then H+1 misses restore H. Static errors decrease by one, adaptive errors increase by m. At m=0 adaptive errors tie. The separate m=−1 sentinel yields one pooled error and zero split errors. All 180 archived rows agree. This construction has limiting global excess 1/(2W+2) as m grows. It does not establish tightness of the unrestricted [binary-split bound](../bound/README.md) for actual histories. [Longer providers can mask the effect](../maskcheck/README.md).
