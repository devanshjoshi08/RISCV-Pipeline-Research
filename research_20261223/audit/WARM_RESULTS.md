# Stochastic prefetch and warmup order

The original DPC4 Berti build in this study uses out-of-range shift counts in one burst loop. All unguarded Berti results below are conditional on this local binary. They do not establish a general warmup effect. See zig_valid.diff for the comparison guard.

## Independent replay

Run python3 warm_gate.py > warm_gate.csv 2> warm_match.log, then python3 warm_replay.py > warm_replay.csv 2> warm_replay.log. The scripts compile inside local temporary directories. They reuse the guarded core monitor plus pinned native predictor tapes and the 1C.fullBW.baseline shared objects. The archived trajectory inputs and protocol text are hash checked. In every run all direction decisions, including warmup, come from the native B tape. Only the return boolean controlling warm fetch grouping is inverted for qualifying A/B disagreements in the alternate run. Eligibility requires a fast warm conditional with architectural ordinal <500000, actual taken, and matching predicted BTB target. Of 455 direction disagreements 184 qualify. Natural pair result verifies the parent's canonical ROI JSON SHA and the entire detailed recovery log in both schedules.

|Pythia action treatment|B stops|A stops|Difference in detailed cycles|
|---|---:|---:|---:|
|Native, local binary|1,879,518|1,863,751|15,767|
|Greedy with random draws consumed|1,866,693|1,866,693|0|
|Shared draws at matching demand events|1,879,518|1,857,162|22,356|
|Only warmup forced greedy|1,867,605|1,867,605|0|

All entries are 1M instruction intervals, possibly plus one due to grouped retirement. Both schedules match retirement exactly within each treatment. The matched-demand treatment costs no change on self-replay, reuses only the realized random choice to explore and corresponding random action when exploratory, preserves greedy updates and untouched native RNG elsewhere. On the alternate run it matches 11,341 LOAD events, defaults to native at 521 unmatched, leaves 519 unused, suppresses 16 random actions and injects 15. PREFETCH calls are excluded because they lack reliable instruction IDs. The matched test is a diagnostic and changes the proposal policy.

The first warmup forecast timestamp difference occurs on ordinal 16,459. 10,108 out of 500,408 warm timestamps differ. Comparing native Pythia calls, all ε-greedy decisions and random action IDs match by ordinal through the shorter 16,783-call trajectory. Of 7,643 common unique detailed LOAD events keyed by instruction ID, PC and virtual address, 7,595 change ordinal and 3,475 change physical address. Among these, 28 events receive exploration on only one trajectory and total chosen actions differ at 4,684 events. Three warm exploratory actions occur identically in both natural trajectories at zero-based Pythia calls 1,053, 3,330 and 3,697. Suppression of those three actions alone leaves 1,377 differing warm fetch timestamps while the detailed core results and Pythia events agree. This changes the learning policy and cannot be attributed to shared RNG drift.

## First identity divergence

Comparing Pythia callbacks at the L2 cache, the first different timestamp appears at zero-based ordinal 1,340, and the first changed physical address at 4,675. The first changed tuple of access class, instruction ID, PC, virtual address occurs at ordinal 4,756, also the first differing action. B-stop execution presents a prefetch to 0xfffffffffffffa80 and A-stop execution a demand. The 1,508,192-record Tango prefix contains no effective address with bit 63 set. Both original page maps contain virtual page 2^52−1 assigned physical page 15912353 at cycle 19,569. The first diverging call is evidence of invalid prefetch addresses reaching a later learner. It is not the first differing time or proof of causal dominance.

## Offset validity and counterfactual

Run python3 zig_gate.py > zig_gate.csv 2> zig_gate.log followed by python3 zig_summary.py > zig_summary.csv and python3 zig_compare.py > zig_roi.txt. The first script records a four-line minimal guard diff, builds that source in an isolated temporary directory, and then tests two safe instrumented behaviors. Guarding each shift with a uint64_t index comparison against 64 rejects negative and over-63 offsets while preserving relative order and each other candidate action. Explicit masking instead treats those indices as shift counts modulo 64, keeping original unmasked address arithmetic. The latter emulates the local source binary's behavior without invoking undefined shifts. Each of the two schedule replays exactly matches its relevant reference in canonical JSON, complete-event, forecast and Pythia callback hashes. zig_summary.py enforces all equivalence checks. Policy 4 is the minimal guard, 6 the metered guard, 5 the masked emulation. Counting only accepted prefetch queue requests avoids confusing invalid tests with actual traffic.

|Detailed schedule and policy|Cycles|Invalid accepted bursts / total bursts|Outside generating page|Top-bit set|Top-bit calls at L2 Pythia|
|---|---:|---:|---:|---:|---:|
|B stops masked|1,879,518|579 / 5,326|417|368|89|
|A stops masked|1,863,751|569 / 5,572|458|386|66|
|B stops guarded|1,870,985|0 / 4,965|0|0|0|
|A stops guarded|1,870,985|0 / 4,967|0|0|0|

In the zero-distance zigzag case the loop remains active when either candidate is still in range. The positive index may already be at least 64 and the negative leg may be below zero. Each leg performs an unchecked shift test. Casting the negative index to unsigned through OR with the page creates a spurious address near the end of the 64-bit address space. In both unguarded schedules the first accepted negative-index burst occurs in warmup at cycle 18,726 on PC 0x1152a0c5, reference address 0x4dd337f80014, offset −63, generated target 0xfffffffffffff040. The first accepted positive oversized index is 116 at cycle 31,740. All observed invalid attempts occur in the zigzag pair. Nonzero-distance branches are guarded too because prior burst state can be carried over.

The guarded pair converges to equal cycle counts with 16,696 Pythia events each and identical dynamic identities, physical addresses, actions and exploration assignments. Forecast timestamps still differ for 1,723 warm records and 3,059 detailed records. The ROI counters have 18 differences including three extra L1D prefetches, one fewer L1D demand miss and 32 fewer L1I demand misses under A stops. A cycle tie does not imply total trajectory equality. This counterfactual removes the observed cycle effect on this Tango slice. It does not prove the same phenomenon absent on other workloads or all warmup sensitivity caused by this issue. Existing public DPC4 and related Berti versions are implementation-specific, and these checks do not establish broader impact.
