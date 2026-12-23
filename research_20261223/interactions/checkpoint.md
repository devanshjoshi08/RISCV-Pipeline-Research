# Control and memory experiments

These are diagnostic trace screens. No IPC or realizable predictor gain follows from a structural count or an oracle using current addresses.

## Data and replay

The 95 files in spec.csv, late.csv and regions.csv are disjoint [Zenodo SPEC CPU2017 ChampSim trace](https://zenodo.org/records/10960004) prefixes, each verified by SHA-256. Each row gives the original remote filename and byte count. Use its first `bytes` bytes in `<program>.xz` under CHAMP_SPEC, CHAMP_LATE or CHAMP_REGIONS. The cached defaults appear in run.py. Each run decodes 3 million 64-byte input records, warms for 500,000 and measures 2.5 million. These 20 programs have unequal counts of short regions. They do not constitute SimPoint-weighted estimates. Inputs contain correct-path addresses, no instruction encodings or memory widths.

The baseline uses [CBP 2025's TAGE-SC-L](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h), SHA-256 38d6ac9cfac2483a83275f2fb295ad7b7a9f2d0efc3bcf787ecb0bf904037da6, on unscaled x86 instruction addresses with in-order training and history tracking across conditional and unconditional branches. Conditional classification follows ChampSim's register convention, assuming the branch flag. This screening setup does not model fetch bandwidth, wrong paths, resolution scheduling, penalties or delays. The CBP reference code is included at compile time from a user-supplied checkout.

```sh
cd research_20261223/interactions
make census paired CBP=/tmp/rsd-e18/cbp XZ=/opt/homebrew/opt/xz
for set in spec late regions; do
    python3 run.py census "$set" "census_${set}.csv" 3000000 500000 0
    python3 run.py paired "$set" "paired_${set}.csv"
done
python3 summarize.py census_*.csv
python3 score_pair.py paired_*.csv
```

## 1. Learn future miss offsets around difficult branches

Hypothesis. A load feeding a mispredicted branch may reveal a correct-path cache line before successor instructions execute. If acquisition histories for both directions agree on an offset from the feeder's line, a branch-independent prefetch could be feasible. [WPUP](https://users.ece.cmu.edu/~omutlu/pub/wpup_hpca08.pdf) already targets useful wrong-path episodes. [B-Fetch](https://people.engr.tamu.edu/djimenez/pdfs/ieeecal2011_bfetch.pdf) already predicts future memory addresses from preceding branches and register context. This test concerns repeated relative offsets, with no claim of actual wrong-path equality.

Method. The most recent load ancestor is propagated through register dataflow up to 32 instructions. Each conditional records the first four distinct modeled L1 load-miss offsets in its next 64 instructions. Entries replace the last list keyed by branch PC, feeder PC and direction after the entire window. A generic list omits direction and branch PC. A load miss is attributed at most once to the latest mistaken branch within 64 instructions. LRU cache levels of 32 KiB, 512 KiB and 4 MiB use 64-byte lines, 8/8/16 ways, write allocation and instant fills. L2 and LLC observe only upper-level misses. A correct last byte-stride line or a resident neighbor are overlap diagnostics, not a real prefetch baseline.

Result. Of 2,464,102 modeled L2 load misses, 342,090 occurred within 64 instructions after a mispredicted conditional. Only 3,072 matched a previous same-direction offset, 802 matched both directions, and one mcf region supplied 651 of those 802. Only 262 same-direction matches lacked all three simple overlap indicators. The signal is too narrow to justify timing validation. The screen does not exclude other choices of anchor, prefetcher or wrong-path reuse.

## 2. Compare address pairs and access provenance

Hypothesis. Ranking two objects by previously observed branch outcomes may generalize to novel pairs better than memorizing outcomes per address. Prior [ABC](https://hzhou.wordpress.ncsu.edu/files/2022/12/hpca08_ieee.pdf) and [EXACT](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/paper_CF-7.pdf) already exploit load addresses and store updates.

Method. Propagate two youngest load origins through registers, cutting propagation at non-flag-writing loads. Memory operands of flag-setting instructions may combine address and data dependencies. Use the current provenance, current load addresses and aligned 8-byte store versions as oracles. The backward horizon is 128 instructions. Each alternative trains an unbounded, hash-keyed predictor and a separate per-branch 4-cell chooser split by TAGE confidence and correction direction. The chooser earns one point per fix, loses one per harm and activates at three. All updates are immediate. The version approximation can miss an overlapping store or invalidate nonoverlapping bytes. Pair models have a narrower eligible population, so the raw differences are screening signals. Current virtual addresses typically appear too late to use at fetch.

Result. For 237.5M measured instructions there are 560,210 TAGE errors. Averaging per-program MPKI reduction equally across the 20 programs, single address achieved 0.1965, pair 0.1500, one score per object and branch 0.1261, previous writer PC 0.0811, four-part access context 0.1021 and PC bias control 0.0050. Removing leela cuts the writer result to 0.0385 and ranking to 0.0879. Null random and unconditional-inversion selectors lose 696 and 348 predictions pooled. Neither ranking nor access provenance establishes an advantage over simple address context. Loading another predictor before addresses are available would require independent evidence of timely address prediction.

## 3. Cross-PC value correlations in SPEC CPU2026

The discovery input is the top-weight prefix per program in [the ChampSim2 release](https://traces.rbera.com/champsim2/spec26/). See ../inputs/spec26_prefix.csv for URLs, offsets and SHA-256. For each of 14 x86 programs use the first 1,800,000 v2 records with 300,000 warm-up. run26.py verifies each 16 MiB compressed prefix in CHAMP26_ROOT, default ../scratch/traces/spec26. The following commands are independent of the 2017 screens.

```sh
make check26 span26 anchor26 usage26 link26
for m in check span anchor; do python3 run26.py "${m}26" "${m}26.csv"; done
for m in usage link; do
    python3 run26.py "${m}26" "${m}26.csv"
    python3 run26.py "${m}26" "${m}26_d128.csv" 1800000 300000 128
done
python3 score_anchor.py anchor26.csv
python3 score_usage.py usage26.csv usage26_d128.csv
python3 score_link.py link26.csv link26_d128.csv
```

Inputs have virtual addresses and memory bytes. check26 found no disagreements between a read and its nearest prior access for 17,781,333 bytes following a write and 23,296,374 following a read. The test does not validate the instruction decoder. A target reads one scalar integer-category memory operand of 1, 2, 4 or 8 bytes with a single nonzero destination excluding flags and instruction pointer, no store or branch. A prediction supplies raw memory bytes zero-extended to 64 bits, not an architectural register result. There are 3,363,350 measured targets in 21M instructions. span26 screens pointer-like values and earlier events only. It uses the target address as a diagnostic oracle.

The main preliminary baseline uses unbounded target-PC and path-conditioned last-value and inflight-adjusted stride predictors. The path digest XORs branch PC hash bits and taken outcome into a four-bit symbol for each branch. Context depths are 0, 4, 12 and 24 bits. At macro t, updates are visible for n + delay < t. All confidence counters measure consecutive matching outcomes, with maximum confidence winning. Unless indicated, delay and threshold are both 32 instructions and training occurrences respectively. Values are compared exactly with unsigned 64-bit wraparound. “Additional” means predicted when the baseline abstains. An error counts as an incorrect speculative value, independent of its consumption or squash cost.

anchor26 studies last-value, stride, current-EA address-value delta, and differences from prior memory addresses and values. For every target PC and candidate source (PC, write bit), learn a constant difference from the latest visible source instance. Consider only the most recent 64 memory events, suppress duplicates of a source, reject values wider than 8 bytes, bound signed differences by ±4096, prefer the longest streak and break ties by recency. When training replay exactly the event boundary used at prediction. The address replay control can read a stale value, and the current-EA control is unavailable early. Neither is a serious competitive address predictor. The unbounded value relation adds 17.7341 correct and 0.0740 incorrect values per thousand macro instructions. Independent ../frontier/cross/replay32.csv matched those counts. Only 0.2815 of the additional correct values coincide with an L1 miss. Transitive consumers within 32 instructions are a use heuristic with no dependence-slack test.

usage26 independently reproduces the 14 additional-correct and error counts with attribution. Of the 17.7341 correct, 8.9309 match the source EA (5.2282 load and 3.7027 store), 8.4524 differ in both EA and PC. Requiring at least two value changes during a stable difference streak leaves 6.7192 of the latter, 4.0966 equal and 2.6226 nonzero. sqlite, vpr and gem5 supply most of the last category. A 128-instruction delay cuts total additional correct to 11.6012 and changing cross-address to 4.0543. Different EAs can overlap at byte granularity. “recent” and “shortstore” refer to exact starting EA within 256 instructions. All address labels are post hoc.

### Finite control

link26 uses direct-mapped 16-bit source and target fingerprints, 1024 target rows with two links each, 256 source entries, 256 reverse entries each for exact and page-bucket values, and 7-bit confidence. Reverse lookup is restricted to validation. Replaying the sampled older history would require an extra FIFO and source bank. These are algorithmic bounds only. Hash collisions, absent links, overwritten sources and replacement reduce coverage. The same-EA (rar) control trains pairs only on matching addresses, widths and values including store or load sources. Equality (eq) learns arbitrary exact values. Position (pos) learns dynamic memory distance with zero or small value difference. The proposed delta learns static source identity with exact or low-12-bit difference. The load variant forbids stores as sources. The norecent variant suppresses training after a recent store to the target EA and is a diagnostic only. Independent predictors are compared by union of confident proposals, giving the controls additional combined state. These are simplified controls inspired by [RAR](https://www.eecg.toronto.edu/~moshovos/research/rar-micro32.pdf), [equality prediction](https://doi.org/10.1109/MICRO.2016.7783707), [gDiff](https://hzhou.wordpress.ncsu.edu/files/2022/12/isca03.pdf), [EgDiff](https://doi.org/10.1109/ISCA66397.2026.00053) and [CgDiff](https://doi.org/10.1109/TC.2026.3724502). No reproduction of their full designs is implied.

With lag 32, additional correct/incorrect per KI are 4.888/0.009 for rar, 6.887/0.018 for eq, 3.342/0.019 for pos and 7.702/0.024 for delta. Delta contributes just 0.680/0.0057 after the union of all three and the original baseline. Of the 0.680, 0.456 have different PC, EA and value, and 0.043 miss in the simple 32 KiB L1. vpr and ns3 supply 78% of the 0.680. At lag 128 delta contributes 3.863/0.014 after the original baseline and 0.681/0.005 after the union. First-order coverage does not establish useful speedup. These results discourage pursuing the nonzero arithmetic extension in isolation.

### Critical-path falsification

```sh
make critical26
python3 run26.py critical26 critical26.csv
python3 run26.py critical26 critical26_live.csv 1800000 300000 32 0
python3 run26.py critical26 critical26_lagmerge.csv 1800000 300000 32 32 32 6 320 12 1
python3 run26.py critical26 critical26_livemerge.csv 1800000 300000 32 0 32 6 320 12 1
python3 run26.py critical26 critical26_deep.csv 1800000 300000 128 128 32 8 192 140
python3 run26.py critical26 critical26_deep_live.csv 1800000 300000 128 0 32 8 192 140
python3 run26.py critical26 critical26_deep_lagmerge.csv 1800000 300000 128 128 32 8 192 140 1
python3 run26.py critical26 critical26_deep_merge.csv 1800000 300000 128 0 32 8 192 140 1
python3 score_critical.py critical26*.csv
TRACE_LINKS=1 ./critical26 ../scratch/traces/spec26/734.* vpr 1800000 300000 128 0 32 8 192 140 0 >/dev/null 2> vpr_debug.csv
```

Counterfactual earliest issue graph with explicit register dependencies, byte-overlapping stores within a ROB window (up to four predecessors per operation), dispatch/retire width and ROB capacity. Base configuration has width 6, ROB 320, L1 hits at 4, other loads at 12. Deep variant has width 8, ROB 192, 512 KiB L2, L2 misses at 140. Perfect control, sufficient issue ports and no error penalty. The “merge” diagnostic constrains later same-line L1 hits to complete after the preceding in-window load miss. It can overconstrain out-of-order hits and has no bank or MSHR model. All outputs are screening counts, not speedup estimates. Store data and load bytes are assumed accessible on completion of the source macro. “Live” identifies a preceding source at dispatch even if unready, then waits for its actual completion and an additional cycle for a nonzero delta. Feedback remains delayed. Results are usable optimistically before checking true loads, whose completion still gates retirement.

The union prioritizes the original PC/path predictor, finite rar, eq and pos, then fullpos, an unbounded search over all 64 dynamic memory distances and 64 load-only distances in each of the same path contexts. The plus lane takes delta only on union abstentions. A backward walk of the reference graph marks every tied longest path to final retirement. “crit” counts timely correct extra predictions on such paths and need not imply positive savings. “chainhit” counts timely correct L1 hits with a register path to another load. It ignores slack. “w10” and “w25” subtract 10 or 25 cycles per extra mistake as sensitivity tests only.

Base graph with 32-macro delay finds 8842 additional correct and 83 incorrect values, 7647 timely, 6654 L1-hit chains and just 6 on any longest path, 3 of which belong to L1-hit chains. The plus lane saves 29 aggregate cycles before any recovery cost. Live source identity leaves 1170/90, 172 timely, zero critical. The apparent positive effect in the deep variant (equal-program 0.134% delayed and 0.141% live) is fragile. A single vpr pair accounts for 147 of 148 critical live hits, with a constant +64 value difference and −40 address difference, usually eight instructions apart. Constraining outstanding same-line fills cuts the deep means to 0.0201% delayed and 0.0035% live. This plus the strong positional controls and poor cross-program support argues for pivoting away from isolated affine static links.

## 4. Can a previous value or address shortcut a later address?

```sh
make addr26 offset26
python3 run26.py addr26 addr26.csv
python3 run26.py addr26 addr26_eta.csv   1800000 300000 32 16 6 320 120 12 1 1 3
python3 run26.py addr26 addr26_old.csv   1800000 300000 32 16 6 320 120 12 1 1 2
python3 run26.py addr26 addr26_ready.csv 1800000 300000 32 16 6 320 120 12 1 1 4
python3 run26.py addr26 addr26_loose.csv 1800000 300000 32 3  6 320 120 12 1 1 3
python3 score_addr.py addr26*.csv
python3 run26.py offset26 offset26.csv
python3 score_offset.py offset26.csv
```

Prior work includes [dependence-based linked-structure prefetching](https://ftp.cs.wisc.edu/sohi/papers/1998/asplos-prefetch-lds.pdf), [IMP](https://pages.cs.wisc.edu/~yxy/pubs/imp.pdf), [path-based address prediction](https://cseweb.ucsd.edu/~calder/papers/MICRO-00-PSB.pdf), [ICP](https://arxiv.org/abs/2605.15645) and [US11775440](https://patents.justia.com/patent/11775440). Producer/consumer PC tables with learned source-value offsets and address deltas already exist. New work would need to isolate a distinct source of timely and nonredundant acceleration.

issue26.hh builds one correct-path graph per prefix. The default has a 320-macro ROB and width 6, register dependencies, approximate stack folding for implicit stack-pointer writers, and true store overlaps as in the previous graph. A 32 KiB L1 and 512 KiB L2 assign 4/12/120-cycle service with outstanding load-fill constraints. TAGE-SC-L training is immediate and a mistaken conditional postpones dispatch until 12 cycles after its computed resolution. A correct speculative address can start a read before the natural register inputs are all ready, subject to store dependencies. The returned value is held until at least one cycle after the actual address resolves if the lookup began early. Wrong guesses receive normal latency with no resource or recovery penalty. Unlimited issue ports, no MSHR or bandwidth limits, correct-path trace order fills and instantaneous feedback for control make these diagnostic results only. Percentages below are equal-program mean reductions in graph length.

addr26 uses 32-macro training delay and 16 matching observations. The local predictor uses PC/path last-address and adjusted stride. pos_v and pos_a learn per-target-PC differences to the previous 64 memory and 64 load-only positions, from either the value or address. pc_v and pc_a instead use the latest event of each source PC with a read/write indicator among 64 memory events. Signed differences are restricted to ±4096. Only normal targets from screen 3 are selected. The basis combines local and both position predictors. The all lane adds both source-PC predictors. Combined candidates use oracle arbitration by earliest **correct** successful lookup, so errors there understate predictor costs. A source becoming available late can still start an address computation one cycle later. Reference-schedule source times determine the ETA and readiness sensitivity choices. The full address oracle at dispatch reduces graph length 14.55%. Allowing any nearby earlier value or address as a perfect oracle yields 8.33%. These exploit coincidental proximity, including unrelated pointers on the same page.

The maximum-run policy yields 1.036% for basis, 1.835% after adding pc_a and 1.940% for all. cppcheck alone contributes 0.63 percentage points to the 0.90-point increment. Standalone pc_v improves from 0.232% with maximum confidence to 1.051% with ready-source priority, 1.684% using earliest reference arrival and 1.670% choosing the oldest reliable source. These variants give only 1.940%, 2.001%, 2.355% and 2.346% for all. A threshold of three yields 2.59% for basis and 3.43% for all with 4.01 wrong values per KI even under oracle arbitration. That rate motivates a stronger diagnostic before scaling this design.

offset26 separates memory sources into nearest load nodes on the target's register paths, transitive register ancestors behind a load, and all other recent memory events. In a 64-event window it scores earlier raw data within different signed distances of the target address. The histograms use an unaccelerated reference retirement schedule as a fixed training boundary, which can expose feedback earlier than a fully retimed model would allow. The large difference between the exact match (0.286% mean graph reduction), ±64 (2.392%), ±256 (3.927%) and ±4096 (7.328%) oracles mostly disappears with an explicit recurrence constraint. A four-entry MRU history per target, source PC and ancestor class with ≥8 observations leaves 3.626% even with oracle selection. Stable deltas for just the most recent source instance per class leave 2.202%, and including the four most recent instances leaves 2.221%. Oldest qualifying source selection gives 1.926% and 1.944% respectively, before any error cost. Restricting the latter oracle to already retired sources leaves 0.276%. The previous-instance rank extension lacks evidence of value. Counters of changes among source instances sharing a target update use the preceding target sample within the same source bucket, potentially undercounting changes for older ranks.

## 5. Partial address validation through page translation

```sh
make vpn26
python3 run26.py vpn26 vpn26.csv
python3 run26.py vpn26 vpn26_best.csv       1800000 300000 12 48 10 2048 0 6 320 120 12 96 1
python3 run26.py vpn26 vpn26_overlap.csv    1800000 300000 12 48 10 2048 1 6 320 120 12 96 1
python3 run26.py vpn26 vpn26_aggressive.csv 1800000 300000 12 120 14 8192 0 6 320 120 12 64 1
python3 score_vpn.py vpn26*.csv
```

Could pointer occurrences predict page translations early even if they fail to identify a cache line? Compare [PCAX](https://arxiv.org/abs/2408.15878), [agile translation prefetching](https://www.cslab.ece.ntua.gr/~vkarakos/papers/isca21_agile_tlb_prefetching.pdf) and [content-directed prefetching](https://course.ece.cmu.edu/~ece447/s15/lib/exe/fetch.php?media=cooksey.pdf). The v2 records have neither page sizes nor physical mappings. Assume 4 KiB pages and a 96-entry six-way DTLB backed by a 1536-entry 12-way STLB. The first memory access per macro drives both. Pending same-page first-level fills gate dependent hits. Miss costs of 10/48 cycles are assumed inclusive, normally overlapping the first four cycles of a load. The overlap variant allows full overlap. All speculative translations are free and never evict other translations.

Any eight-byte loaded or stored value at least 65536 from 2048 earlier macros can be a page candidate if its upper address matches the subsequent demand. A source observed before DTLB eviction is discarded. The original screen retains the oldest witness per type. The best variant permits the earliest available out-of-order source and retains PC predictions across DTLB evictions. “easynear” grants accurate last page and address or page stride per PC, adjacent recently accessed pages, pointers within one line, and learned source PC offsets. These are optimistic overlapping controls. The plusnear lane adds the pointer-page oracle. Mode-specific diagnostics about source properties are computed from the earliest raw pointer source, so only interpret these columns for value mode.

The main best schedule sees 4.7365 DTLB and 0.4745 STLB misses per KI. A perfect early VPN for every miss yields 3.2593% mean reduction. Value pointers alone yield 0.2634%, with 0.564 timely sources and 0.0456 timely page walks per KI. After easynear, the remaining improvement falls to 0.0255% and to 0.0022% with complete overlap. Even a 64-entry DTLB, 14- and 120-cycle miss costs, and 8192-macro lookback give just 0.1013% additional coverage in graph length. This direction is parked on these inputs.

## 6. Independent inference cache validation

See [the controlled XNNPACK and ggml replication](inference/checkpoint.md). Loop order, software tiling, operand width and trace splitting materially change the conclusion.

## 7. Ordering merged misses at refill

```sh
make fill26
python3 run26.py fill26 fill26.csv
WINDOW=1 python3 run26.py fill26 fill26_window.csv
WINDOW=1 python3 run26.py fill26 fill26_wide.csv 800000 150000 8 512 36 14 42 170 3 12 0 0 0
python3 score_fill.py fill26.csv fill26_window.csv fill26_wide.csv
```

First 800k macros per SPEC26 discovery prefix including 150k warm. These are screening simulations. The in-order macro decoder obeys the current ROB and immediate TAGE-SC-L correct-path branch stalls. Out-of-order issue tracks register and recent overlapping store dependencies and oldest-ready arbitration on separate load, store and arithmetic queues. Default width 6, ROB 320, up to three loads, one store and six nonmemory macros per cycle. A load fully covered by a still-live or recently retired store forwards. Other accesses probe L1, merge by line, or allocate up to 24 outstanding lines with 4/12/36/120-cycle demand classes. The model approximates write ownership requests on store execution if space permits. One full line may return per cycle. Cache state is filled only at return. Requests less than four cycles before nominal return are treated as ordinary four-cycle hits. Cross-line demands wait for both fragments. Every measured fragment must be accounted as forwarded, hit, late or returned. There is no TLB, prefetch, speculation pollution, load queue capacity or wrong-path model. Every policy replays from the beginning independently, so secondary contention may occasionally let a restricted policy beat instantaneous broadcast.

Policies include return in join order (join), oldest program-order instruction (age), head then direct ready consumers (users) and a hindsight score including actual branch errors and approximate load latency (future). A ready consumer is present in the window and has no missing predecessor other than the candidate. The chain variant looks through three ALU steps. The “broadcast” comparator releases every queued destination immediately. Chunk variants can serve all contained byte ranges in a 16- or 32-byte aligned segment under one grant. Banked modes use three banks by load sequence and replay competes for ordinary load slots. These are inspired by the [XiangShan replay banks](https://docs.xiangshan.cc/projects/design/en/kunminghu-v3/memblock/LSU/LSQ/LoadQueueReplay/) and [miss forwarding](https://docs.xiangshan.cc/projects/design/en/kunminghu-v3/memblock/DCache/MissQueue/), with simplified arbitration. WINDOW=1 additionally charges three cycles if service misses the first available return cycle, shares issue ports for every lane count, banks the three-lane case and checks low-half-first vs first-demand-half-first. The wide sensitivity also disables store forwarding, ownership requests and stack folding.

The 9.1M measured macros have 3.620 fills/KI with multiple waiting destinations. Later joiners unblock 5.383 immediate or short address/branch chains/KI. Only 0.092 groups/KI have a later-issued but older load. Equal-program cycle costs over multicast are 0.240%, 0.054% and 0.016% for oldest-first with one, two and three dedicated slots. Direct ready-user priority improves on these by 0.019%, 0.006% and −0.005%. Three shared replay banks cost 0.101% over multicast and ready-user priority gains 0.002%. The missed-window stress case raises banked age cost to 0.345%, with user, chain and future gains of 0.0075%, 0.0086% and 0.071%. The wider chain result remains 0.012%. Critical-half-first outperforms fixed low-first by about 0.21 percentage points, consistent with familiar critical-word delivery. Deferring this direction.

## 8. Shared instruction and data translation pressure

See [the LLBP screen](server/checkpoint.md). First visits, high-half page reuse and assumed mappings are decisive.

## 9. Reusing a completed read's adjacent sectors

```sh
make fill26 sector26
python3 run26.py fill26 regression.tmp
cmp regression.tmp fill26.csv
python3 run26.py sector26 sector26.csv
python3 score_sector.py
```

The original simulator header snapshot is pre_sector_fill26.hh, SHA-256 a9fe9d82304c0785cf0ec9827c049dfe56b3d7600995d0e1077b46e6d8d04ee9. New optional callbacks in fill26.hh leave all default arbitration CSV results identical. score_sector checks load count, hit count and cycles against those runs.

A nonforwarded in-line read starts a new candidate at completion, after which another issue that hits L1 may use any byte inside an aligned chunk touched by the earlier read. Exact coverage requires containment in the requested bytes. The history tracks the previous 128 macros in program order, or all older unretired reads for queue16. The completion-order fully associative LRU control retains 4–32 lines or sectors at 16B or 64B per entry, also allowing younger completed reads. Both enforce the same program-order line store generation and invalidate on every issuing store, including conflicts with pending accesses. Same-cycle stores and read-modify-write macros are excluded from new source installation. Store generation uses oracle trace-order coverage and actual store execution. There is no external coherence, translation, additional read-port or selection cost. A selected L1 hit returns in two cycles instead of four. These assumptions deliberately favor any extra reusable bytes. Competing ideas include [MALEC](https://eprints.soton.ac.uk/347147/1/__userfiles.soton.ac.uk_Users_spd_mydesktop_MALEC.pdf), [compiler-controlled bypass](https://www.cs.fsu.edu/~whalley/papers/cgo2013.pdf) and [line buffers](https://websrv.cecs.uci.edu/~papers/compendium94-03/papers/2003/islped03/pdffiles/11_5.pdf).

All 14 discovery prefixes, each 650k measured macros. Equal-program mean speedup is 0.488% for exact bytes, 0.741% for 16B sectors and 0.816% for a 16-entry 16B LRU alone. Adding 16B reuse to exact coverage and that LRU adds −0.002%. After exact coverage and an eight-line 64B LRU, 16B adds 0.048% mean and 0.141% maximum, even full 64B adds 0.102% mean. Only 0.009 hits/KI outside these controls directly consume the earlier qualifying load register. All eligible L1 hits at two cycles improve by 3.482% mean and 3.078% median. The ordinary small-buffer controls and weak residual close this hypothesis.

## 10. Partial address steering

```sh
make steer26
python3 run26.py steer26 steer26.csv
python3 run26.py steer26 steer26_earlier.csv 0 2 2
python3 score_steer.py steer26.csv steer26_earlier.csv
```

Inspired by early cache-set resolution and [parallel AGU and cache access](https://ftp.cs.wisc.edu/sohi/papers/1995/micro.zcl.pdf), compare predictions of full EA, full line, full 16B sector, set [11:6], row [11:4] and page offset [11:0]. Last or stride per PC and 0/4/12/24 bits of correct-path history, in-flight recurrence adjusted using pending instances. Fixed lag 24 macros, confidence threshold 8. Pick uses the highest confidence per projection, best selects any correct candidate meeting threshold, any selects any correct trained candidate. The latter two allow coarsening a more precise projection. Every correct, eligible L1 hit accelerates from four to two cycles. Wrong predictions are free. This optimistic comparison uses the previous coverage eligibility and the same timing engine. It does not test bank conflicts, speculative issue bandwidth, wakeups or area.

At lag 24, going from full-line to set-only prediction improves by 0.0184% on average with pick or best (0.0009% median, 0.2284% maximum ntest). Row improves only 0.0061% over full-sector pick. Even the any oracle gains just 0.0782% for set over line. At zero lag and confidence threshold two, set-only adds 0.0440% for pick and 0.0774% for any. Set aliases across pages are too sparse here. No broader claim about other predictors or machine configurations.

## 11. Early branch redirection while an ancestor load is outstanding

```sh
make early26 hints26 distance26
python3 run26.py early26 early26.csv
python3 run26.py hints26 hints26.csv
python3 run26.py hints26 hints26_long.csv 4 1800000 1000000
python3 run26.py distance26 distance26.csv
GATE=1 python3 run26.py distance26 distance_gate.csv
python3 score_early.py
python3 score_hints.py hints26.csv hints26_long.csv
python3 score_distance.py
```

If a mispredicted conditional is waiting, let fetch restart after the normal 12-cycle repair cost at the first eligible signal. The outstanding load, branch, retirement and all data dependencies remain live. A new optional callback in fill26.hh checks before dispatch, starting one cycle after the branch dispatches. The always-correct signal is an oracle. Real recovery would need training, partial-information lookup, false-redirect costs, register checks, wrong-path costs and proof of freshness. Correct-path dispatch suppression already reveals an error in this model. No mode is a working predictor.

A register walk in early26.hh stops at every nearest load or 128 preceding macros. Any outstanding feeder may qualify from four, ten or twenty cycles after load issue. Compare all candidates, sole candidate and 1–8-byte feeder. For each branch/load PC and width, the zero and bit modes require at least 32 prior 64-macro-delayed examples, at least four examples of each direction, and perfect correlation so far with zero/nonzero or one of bits 0–62. Future errors receive no negative cost. The fresh test consults the current load value while still outstanding as if some side metadata knew it. The earlier predicate literature includes [ABC](https://hzhou.wordpress.ncsu.edu/files/2022/12/hpca08_ieee.pdf), [SLB](https://class.ece.iastate.edu/tyagi/cpre581/papers/HPCA13SLBPredictor.pdf) and [zero-value caching](https://research.chalmers.se/en/publication/94515).

Additional screens in hints26.hh. Exact history requires all bytes last observed by loads or stores of at most eight bytes, equal to current bytes and at least 321 macros older. The delay ensures earlier retirement under this ROB model. No partial-store or external coherence claim follows. ABC is an ideal comparator for a matching previous outcome at branch PC and actual EA at least 321 macros old, allowing arbitrary stale aliases, squashing any errors for free. It is not a reconstruction of the paper. The union uses either successful source. Priorline allows an earlier read of the same line to supply unobserved bytes if old enough with no later overlapping observed writes. This is optimistic for coherence and conservative about intervening partial updates and short gaps. The distance26 upper screen applies a fully associative LRU gate over distinct EA+size signatures. Its extra gate excludes any ABC opportunity for the same feeder, without requiring disjointness across other feeders. Oracle admission uses the hindsight union of previously useful producer PCs per program and access class. Tags and payload verification cost nothing, and even stale retained keys can supply a new exact-history summary. The distance CSV reports baseline dynamic opportunities. Its line field reflects reuse at the last demand to the line, which can be another outstanding request. The local field counts events of a particular producer and the word field counts distinct EA+size signatures. Filtered entries count hindsight-selected signatures and never imply a real selection policy.

Equal-program speedup percentages. In the first interval [150k,800k), an oracle answer four cycles after issue for any waiting branch adds 6.413% mean, 2.840% median, 42.831% peak on abc. The single-feeder version adds 3.077% mean. Current zero or single-bit summaries add 0.984% mean and 0.227% median. Exact prior summaries add 0.063%, or 0.031% beyond ABC. Previously seen lines with earlier unobserved bytes and excluding ABC add 0.021%. Most apparent exposure arises from first touches, including other bytes in outstanding lines.

Do not treat the first interval as representative. In [1.0M,1.8M), after 1M warm on the same prefixes, any 1–8-byte feeder oracle adds 4.103%. Exact prior summaries add 0.470% mean, and 0.324% after ABC with median 0.007%. GCC and LLVM show 1.89% and 1.79% when suppressing ABC-supported feeders. The GCC median prior distance is 303,117 macros or 23,374 distinct words and is consistent with the paired traversal identified by [the separate memory observer](../memory/gcc.py). LLVM has 59,177 macros or 3,159 words, and many opportunities follow stores. Across the 14 runs, after ABC the 2,048- and 8,192-word gates leave 0.033% and 0.148% respectively at four cycles, with zero median. Oracle admission at 2,048 slots gives 0.169%. Median time remaining for GCC, LLVM and gem5 is eight cycles. At ten-cycle delivery, even perfect 8,192-word admission averages 0.136%. The concentration in two compilers, area, near prior work and tiny broad residual make this a weak direction. The large oracle indicates that different mechanisms addressing the dependency could remain valuable.

## 12. Reaching a shared suffix before branch recovery

```sh
make join26
python3 run26.py join26 join_more.csv
python3 run26.py join26 join_more_long.csv 1800000 1000000
python3 score_join.py join_more.csv join_more_long.csv
```

The earlier join26.csv and join26_long.csv are six-mode subsets. This is a committed-trace diagnostic, without actual wrong paths. See [control independence](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/paper_HPCA-5.pdf), [wrong-path reconstruction](https://heirman.net/papers/ispass2023wrongpath.pdf) and [selective flushing](https://heirman.net/papers/eyerman2021selflush.pdf).

For each mispredicted conditional with an unresolved feeder at issue+4, find the earliest predicted intersection of a previous taken and previous untaken arm. Each recorded arm is at least 320 macros older than its last sampled instruction. Limit arms to 128 macros without looping back through the branch. Require four common PCs in the earlier pair and four dynamically matching PCs at the predicted rejoin in the current correct trace. Within their 64-macro shared suffix, invalidate registers modified by either the observed correct arm or the earlier opposite path. Record only loads not using these registers, propagate actual previous register completion times and reject actual stores feeding a suffix load from after the branch. Base also rejects addresses computed from a suffix load or after a tainted branch. The chains variant admits earlier loads using their actual delay. The through variant speculates past tainted branches while still requiring shared PCs. Perfect permits all current correct-path suffix PCs even past divergence. Ideal also grants all target addresses independent of registers.

Earliest hypothetical issue is three cycles after notification plus nominal six-wide dispatch distance and two issue cycles, subject to estimated source readiness. Require issue before branch resolution and before the original demand. Deduplicate by line and return tick. Gross means the sum of earlier issue leads capped at actual miss latency beyond four cycles, normalized by cycles before any overlap or competition. It is not a speedup or a formal bound. Natural predicted-arm dispatch assumes that the prior opposite path represents the live wrong arm and that it suffers no resource stalls or additional branch errors. This optimistic control does not establish what would have happened. Store aliasing on the unobserved arm is unknown.

For [150k,800k) and [1M,1.8M), 0.695 and 0.758 waiting errors/KI give 0.426 and 0.431 matching shared suffixes/KI. Only 0.0033 and 0.0162 timely distinct miss events/KI survive base, with gross 0.013% and 0.080% of cycles. Chains gives 0.060% and 0.182%. Neither shows an event at least four cycles ahead of optimistic predicted-arm issue. Through gives 0.32% and 0.28% gross, perfect 0.75% and 0.54%, ideal 2.85% and 1.76%. Deferring this way of jumping to the suffix. The result does not reject control independence on actual wrong-path workloads.

## 13. Multiple branch errors after recovery

```sh
make cluster26 neighbor26
python3 run26.py cluster26 cluster26.csv
python3 run26.py neighbor26 neighbor26.csv
python3 run26.py neighbor26 neighbor26_long.csv 1800000 1000000
python3 score_cluster.py
python3 score_neighbor.py
```

A redirect can make a value timely for a later branch, an observation already explicit in [US20250245012A1](https://patents.google.com/patent/US20250245012A1/en). The distinct hypothesis is to exploit another word from the same line as an earlier error's feeding load. Both programs eliminate selected future mistakes from the original correct-path TAGE-SC-L stream, leaving the predictor history and labels otherwise fixed. A removed mistake never becomes a trigger. This replay gives free, oracle-selected corrections without claiming actual hardware control or data availability.

For the first and later intervals, 64-macro mistakes that share a dynamic 1–8-byte register-ancestor load with the redirect yield 0.658% and 1.206% mean speedup. A common cache line gives 2.753% and 3.811%. This inflated count includes different generations, a common operand, earlier loads and possible stack accesses. Clean requires a post-redirect load disjoint from every 1–8-byte feeder of the first branch, a common unchanged line with at least one such feeder, no cross-line access and no other shared dynamic feeder between the errors. Clean gives 0.793% and 1.127%, medians 0.215% and 0.325%. Excluding stack-register references gives 0.771% and 1.096%. Requiring the earlier learned zero or bit test for the later branch reduces this to 0.118% and 0.218%, medians 0.054% and 0.057%. This still grants the correct dynamic word position, all bytes at the earlier branch and free suppression of failed overrides. No practical mechanism justified here.

## 14. Scaled cross-PC address deltas in graph kernels

```sh
make graph/scaled
python3 graph/run.py scaled scaled.csv
python3 graph/run.py scaled scaled_relaxed.csv 1800000 300000 1 64
python3 graph/score.py scaled.csv scaled_relaxed.csv
```

Check an EA-to-EA extension of [global delta transfer](https://patents.google.com/patent/US6055622A/en) and a possible cheaper alternative to [Prodigy](https://tnm.engin.umich.edu/wp-content/uploads/sites/353/2021/01/2021.02.Prodigy_HPCA2021_Camera_Ready.pdf). The 23 graph prefixes in graph/manifest.csv use a 300k warmup and 1.5M measured macros each. Consider the most recent instance of each other PC and access slot among 32 events within 128 macros. Each pair learns the closest shift from −8 to +8. Require a streak of four same-shift changes, each within eight bytes of prediction and at least 16 bytes on both sides. Give credit for any correct line prediction with no choice or capacity penalty. The control union includes target-local last line and stride plus unscaled cross-PC transfer.

Mean 12.1229 L1 MPKI, 0.3010 matching any scaled relation and 0.0019 extra. Even a single change and 64 events give only 0.0078 extra. Deferring. The 0.0003/KI reaching twelve cycles of lead in the original model is unreliable. The raw register IDs used for timing can miss real dependencies as shown next. Match counts are independent of timing.

## 15. ISA alias audit and sensitivity

See [the register audit checkpoint](aliases/checkpoint.md). The raw x86 V1 records can break both real and stale chains. Selected GMS and SPEC17 loops show consistent timing differences across two disjoint windows and forced register effects under deterministic execution. SPEC26 V2 is a negative control. The issue is known. Timing from a lightweight graph is diagnostic. Earlier V1 results using unmodified register IDs require reconsideration if interpreted as timing or dependence. V2 and CBP25 use different encodings.

## 16. Merge streams under optimized software controls

[Checkpoint](merge/checkpoint.md) covers 40 Graph prefixes, 109 SPEC controls, four GMS algorithms and three native anonymous SNAP inputs. Strong in-line branch oracle concentrated in selected GMS kernels, since both cache lines were already touched in most cases. Native degree-oriented triangle kernels were faster with membership stamping than scalar merge by 1.88–4.64×. The native control and committed-trace oracle use different execution environments. Defer a specialized two-stream predictor and test temporary membership directly.

## 17. Dynamic membership, reciprocal pointers and register identities

[Checkpoint](absent/checkpoint.md) includes 28 CBP25 first windows, a direct two-live-operand test, warm register state, recency and distance controls. Dynamic marker predicates are only occasionally timely. Reciprocal pointers and load copies often match existing live values, and the extra predicted loads are almost exclusively modeled L1 hits.

## 18. Cross-eviction restoration of old cache-line versions

```sh
make versions/old
python3 run26.py versions/old versions/old.csv
python3 versions/score.py
```

[Temporally silent stores](https://pharm.ece.wisc.edu/papers/asplos2002_final.pdf) and [dusty caches](https://pharm.ece.wisc.edu/wddd/2006/papers/wddd_02.pdf) already cover restoration prior to line eviction. We ask if a dirty version returns to one of the preceding seven *noncurrent* line versions after eviction and reinstallation. Simulate independent eight-way LRU caches from 16 KiB to 1 MiB using SPEC26 top-region 1.8M macro prefixes, 300k warm. Skip all transfers that restore the original visible state before eviction. Count exact recurrence only when every net-written byte in the interval was known in the candidate snapshot and no intervening first-write unknown invalidated the history. The initial implementation failed to reject previously unseen bytes first read and changed in intervening epochs. old.csv includes the conservative mask check. score.py reproduces the frontier lane's original hit, write, dirty, payload and within-epoch restoration counts at all five capacities. There are no observed conflicts between previously tracked bytes and returned loads.

At 32 KiB, 3,517 of 117,811 remaining dirty transfers can reference an older state (2.985%, 0.1675/KI), but only 1.407% of remaining payload after byte masking. Of these 11.6% fit 64 globally intervening dirty transfers. CPython shows 83% older versions but only 246 opportunities in 1.5M macros. ABC and gem5 supply 2,688 of the 3,517 events and almost all need more than 512 intervening transfers. At 64 KiB and 256 KiB the byte savings opportunity falls to 1.098% and 0.294%. No hardware overhead, extra writeback synchronization or multicore effects are priced. Deferring.

## 19. AArch64 load results and within-instruction dependencies

[Checkpoint](multi/checkpoint.md) and [synthetic witness](multi/witness.csv) separate lost logical outputs, integer byte loss, reading the current instruction's earlier register writes and joint readiness of paired results in CBP25. Across 172.8M macros, 45,468 logical destinations went missing and 3,476,910 input reads referenced earlier outputs in the same macro. Under a value-independent split and identical branch miss stream, resolving input timestamps from the pre-instruction register map and combining readiness across writes to the same destination reduces modeled cycles by 6.6–9.8% in four selected media regions. The audit lane independently reproduced the timing issue. This finding constrains comparisons using this simulator. It provides no direct estimate for actual Arm hardware.

## 20. Executable SIMD equivalence

[Held-out value checks and legal encodings](multi/checkpoint.md#held-out-simd-semantics) narrow the repeated-destination evidence. 383,547 test results exactly match functions selected on earlier windows. Two legal AArch64 encodings preserve every dataflow edge and output in synthetic traces yet differ by 12.50% of modeled cycles. Deferring writes within a macro removes the difference in all normalized timing records. Shared-host native timing is inconclusive.

## 21. Independent Tango branch-training audit

[Execution feedback audit](eligibility/checkpoint.md) reproduces all DPC4 target, eligibility, stop, training and predictor logs on six Tango arms. 63 nominally hidden NT labels are revealed via forced redirects. Suppressing hidden NT influence on the indirect history changes 54 conditional visibility decisions and 918 nonconditional miss decisions. A fixed-time comparison still saves 351–385 hit errors on Tango across eight sensitivity checks. This is one selected input with shared learner primitives. Full-label and cheap hidden-negative base controls both have better accuracy.

Verified the [short-table followup](eligibility/checkpoint.md#independent-six-bit-recovery-replay) using only ten low PC bits and a class bit for each of the last three taken controls. All 221,461 bank addresses per Tango arm match. Headroom and contention still need a full implementation decision.

## 22. Control bytes on a caller's cache line

[Screen](carry/checkpoint.md). The next unconditional branch often fits after the call itself. Once conventional line presence and known return links are considered, little distinctive headroom remains in three trace panels.

## 23. Gate-aware quantized projection

[Counterfactual taps](gate/checkpoint.md) certify when low up-projection weight planes cannot affect the dynamically quantized SwiGLU product. Under matching 4-bit or 8-bit up weights and output widths, ≤0.29% of up traffic can be omitted at 64-byte granularity in the tested progressive scheme. A mixed 8/4 setting fares better only at single-token batch size.

## 24. Sparse L1D residency

[Protocol and scoped disposition](splitfill/checkpoint.md). A single in-place shadow tag gave some demand load savings but increased SPEC26 store fills more. Even four extra tags plus sector dirty permissions were weak against a small victim cache. CBP25 web_0_0 was a large outlier. Pivot to direct post-fill reuse at observed timing.

## 25. Miss consumer footprints

[Protocol and constraints](waiters/checkpoint.md). Knowing the waiting demand group before line arrival improves a generous PC + offset + latency predictor by only 0.024 fewer fills per thousand on 14 SPEC26 samples at a 4× dead-to-live threshold. No claim about IPC.

## 26. Early resolution of conditional comparisons

[Evidence and controls](flags/checkpoint.md). AArch64 flag and branch values support a split treatment of old and new comparisons in one stencil. 5.07% modeled reduction on fp_1_0 falls below 0.3% with a longer row prefetch in a separate model. Other workloads stay below 0.03%. Splitting the condition gives 6.62% under no prefetch despite extra misses, and reverses under faster service. No independent hardware contribution established.

## 27. Common branch targets with silent intervening work

[Incidence screen](exits/checkpoint.md). Predicted taken A, observed not taken, followed by taken B to same destination with no observed intervening state change occurs in <0.004 per thousand scored macros in each of five panels. Scope excludes LLBP flags.

## 28. Native conditional selection under changing operands

[Matched recurrences, variable-length decoding and real graph controls](choice/checkpoint.md). U2 reverses the CSEL vs CINC timing comparison on three graph-derived byte streams whose first field always occupies one byte. Branch-based and specialized software remain stronger. The underlying distinction between stable CSEL and CSINC has prior art on this CPU.

## 29. All-source eligibility of branch slices

[Closure and case witnesses](exact/checkpoint.md). On 28 CBP25 samples, ideal ALU propagation through eight levels and resident register tags covers 0.259 of 3.443 MPKI, with 1.59% of baseline misprediction charge. Requiring already decoded intermediates leaves 0.029. A limited inferred-encoding test gives 0.021 in d0/d1 cases and shows out-of-sample failures with perfect timing. Arm has close prior art.

## 30. Pending-load service as a direction correction signal

[CBP25, x86 and initialized graph controls](exact/service.md). A graph distance PC explains almost all of the large measured exposure. PIP, retirement feedback and alternate chunks retain that single-app effect, while membership controls and initialized compact software distance arrays reduce novelty and reach. A cold graph test substantially exaggerates the opportunity.

## 31. Paired memory order and hidden stores

[Independent evidence](halves/checkpoint.md). Raw GPR pairs appear high address first. Read-only and ABI controls support this across 72 windows. Three inferred no-output writes explain all aligned exact-width disagreements, with held-out word evidence. Their modeled timing impact stays below 0.13% at fixed predictions. Paired issue order can change narrow comparisons.

## 32. Exact multi-wave suffix reuse

[Mathematical challenge and controls](reuse/checkpoint.md). Across 1,833 tiny autoregressive models the new backward rule gives exact strings, while blind reuse fails in 798 with conventional coins. An integrated proposal can have higher acceptance in 248 models. A shift family isolates an unbounded expected-prefix ratio in favor of marginal verification under added information.

## 33. Posterior mixtures of sibling rows

[Proof sketch, tree control and MusicGen probe](reuse/sibling.md). Immediate predecessor averaging recovers the adversarial loss. In random panels with a matching tree, incremental pass savings remain at 0–0.41%. Real model overlap improves at significant counterfactual scoring cost, with fresh direct drafting ahead.

## 34. Exact guided masked decoding

[Semantics, controls and tiny-model tests](perm/checkpoint.md). A certificate lets a small set of random positions suffice for exact confidence-weighted selection. For sampled-token confidence, iid candidate lists permit integrating both latent token and order via a polynomial. A conditional posterior update supports frozen-logit selection without replacement on tiny exact cases. At 64 masked positions, four extra masks in stale context and B=8, a three-passage probe achieves 79.83% conditional agreement vs 76.74% common random clocks, 78.44% integrated marks with fixed order, and 81.69% dense latent coupling. This probe measures neither quality nor speed.

## 35. Timing directly certified TLC

[Protocol](perm/BENCH.md), [timing](perm/BENCH-results.md), [finite-law caveats](perm/guard-notes.md). In 12 same-tape cases every arm agreed on all positions, tokens and integer confidences. Standalone FP16 head time improves at 64 and 96 eligible positions. Against a dense compiled full-model baseline, checking every step gives 0.936× on T=64 and 1.046× on T=128. Optimistically dispatching eight steps then rolling back loses substantially. No demonstrated robust full-model gain on this panel.

## 36. Fused decoder challenge

[Reproduction and independent audit](perm/RESULTS.md). A tiled integer sampler supports numerically controlled TLC. Independent packed unsorted dense and reduced host synchronization remove most of the shortlist gain. At T256, R32 scored 1.019× against faster fresh dense controls. No broad latency improvement established.

## 37. Probability of exact completion under a fixed number of row reads

[Anchor theorem](perm/law/ANCHOR.md), [continuous interpolation and controls](perm/law/CONTINUOUS.md). Exact optimum at a homogeneous weight vector for ordered without-replacement draws, 1,008 rational tests. Early completion gaps can exceed 2× against a direct exponential certificate on diffuse weights. On a small matched 32-position block the optimized direct schedule absorbs most gains. No architecture claim, priority unresolved.

## 38. Native challenge to deferred graph distance

[M5 NEON comparison](native_ann/results.md). A custom true 64+64-byte SIFT encoding and a 400+392-byte Fashion variant reproduce 60,693 ordered decisions. Deferral reduces refinement relative to eager, but at ef64 reaches only 0.442× and 0.463× throughput of the better direct controls. Measured on the small warmed indexes and one hardware/software configuration.
