# Nested recurring streams in DPC4 inference

Preliminary data-traffic evidence. There is no measured IPC, energy, or prior-art claim. A single family of inner kernels may explain several labels.

## Inputs and replay

[CMU DPC4](https://github.com/CMU-SAFARI/DPC4/blob/main/README.md) includes 80 ai-ml traces. Local manifests first.csv and second.csv cover 15 model names on two indices each. RWKV starts at 2. Every manifest entry is a checked range of the first 8 MiB compressed and identifies the complete source length. The v1 64-byte gzip layout in ai.hh gives read/write virtual start addresses but no width, instruction class beyond branches, operand values, address-space ID or physical address. Every observed read and write start in survey.csv uses 32 or fewer bits despite frequent high PCs. Assume possible address truncation and cross-object alias. These are phases from common implementations, not 30 independent kernels.

Rebuild from this directory on macOS with the parent DPC4 manifest in ../../scratch/external/dpc4.txt. First two commands fetch only absent prefixes into ../../scratch/traces/frontier_ai. All replays verify stored SHA-256 before access.

```sh
python3 get_ai.py 8 1 > first.check.csv
python3 get_ai.py 8 2 > second.check.csv
cmp first.csv first.check.csv && cmp second.csv second.check.csv
make survey limits distance rings
python3 run.py first.csv > survey.check.csv
python3 limits.py first.csv > limits.check.csv
set -- clip whisper stable-diffusion.cpp-sd stable-diffusion.cpp-v2 vit.cpp-large
python3 shape.py first.csv "$@" > shape.check.csv
python3 distance.py first.csv "$@" > distance.check.csv
LATE=1 python3 distance.py first.csv "$@" > late.check.csv
python3 rings.py first.csv > rings.check.csv
python3 rings.py second.csv > rings2.check.csv
python3 view.py survey.csv
python3 limits_view.py limits.csv 32
python3 distance_view.py distance.csv 32 1 0
python3 late_view.py late.csv 32 1 0
python3 ring_view.py rings.csv 32
```

Read 1.5M macros per input, warm first 100k, then score every event. All reads precede writes in each macro. Default start-only line accounting. Survey repeats require identical read start with no intervening observed write start in the line. Long periodic means same PC and macro distance as previous two observations of that start, distance above 128. The parent independent validator in ../../replication/ai.cc tightens the three-observation PC and cleanliness tests.

## Headroom before candidate design

Bark, CLIP, two SD phases, both ViTs and Whisper have 82–88% long periodic starts. Hot PCs often split into two groups with exact period ratio near 16. Example CLIP walks 640 lines of one contiguous interval and 40 repeatedly from another, interleaved at roughly equal line rates. When one array is advanced to a new region the matching repeated addresses no longer recur. Llama2 predominantly has one stream without temporal reuse and a short recurring one.

Table shows fills per thousand measured macro records at 32 KiB, 8-way 64 B, including write allocation. Fully associative LRU is the same to 0.1 in each listed case. Dirty evictions under LRU are below 0.6 per thousand. OPT permits bypass on reads only. ETA is the best ex post of an unlimited family inspired by [Mockingjay HPCA 2022](https://www.cs.utexas.edu/~lin/papers/hpca22.pdf), not a replica. It uses complete line history, precise set references or global macro time, per-PC last reuse distance with optional hit, byte offset, or smoothing, and maximum absolute distance from expected reuse. ETA+16 is one specific global PC+hit last-distance diagnostic raising expired lines to priority victims 16 macros after their deadline. This rejects the conservative overdue handling in Mockingjay, whose authors discuss why aggressive expiry harms general prediction.

| First phase | LRU | ETA | ETA+16 | Ring prototype | OPT | Fully associative OPT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CLIP | 62.6 | 30.9 | 25.2 | 26.2 | 24.2 | 22.4 |
| SD v1.4 | 248.2 | 180.5 | 176.3 | 180.8 | 175.9 | 166.0 |
| SD v2.1 | 286.7 | 229.9 | 203.5 | 222.2 | 201.6 | 201.3 |
| ViT large | 65.2 | 62.7 | 58.7 | 56.7 | 55.8 | 54.1 |
| Whisper | 113.2 | 56.0 | 45.1 | 52.0 | 43.9 | 40.8 |

limits.cpp also provides SRRIP, BRRIP, LIP, SHiP-like insertion with no sampling, MRU, Belady and OPT allowing all bypass. shape.csv covers 32, 64 and 128-byte lines, assumed widths and read merging. Merge tests suppress repeat same-line requests for N macro positions after a read, until an observed write, regardless of hit. They are idealized pressure tests. distance.cpp separately counts dirty evictions and tests width 64 on every read and write. Large 32 KiB LRU to OPT gaps survive. These tables count traffic in the absence of hit latency, prefetch and OoO timing.

## Bounded first sketch and unresolved issues

rings.cpp uses 64 hashed stride watchers, four stream descriptors allocated when a PC observes a long run of positive strides followed by a plausible backward wrap, and five bits of stream identity and generation plus a valid indication per line. The owner is detected by address adjacency to recent stream heads. A stream can expire or advance to a new generation when its address range moves. In dual-stream phases the stream mode prefers unowned or expired lines, then the most recently used member of the longest active stream. It requires relative recency within each set. The age in the simulator orders lines, it need not be a global timestamp. Optional 16-macro guard variants use time. Coordinate variants use the line's offset relative to the stream head. Cases with fewer than two streams default to LRU. The within-owner LRU control loses essentially all savings in the five rows. First sketch applied unchanged to second.csv finds CLIP 62.6 to 25.7, Whisper 113.2 to 51.7, SD v1.5 and v2.1 both 246.4 to 137.5, ViT-large 60.8 to 15.7. The near-identical SD numbers caution against treating these as distinct evidence.

Known weaknesses include issued vs retired ordering, true width, repeated accesses while a line is filling, prefetch effects and policy learning in large untested workloads. No replica of a fully optimized compiler or physical cache is implied. Closest conceptual comparisons include [predictive buffer management for database scans](https://www.vldb.org/pvldb/vol5/p1759_michalswitakowski_vldb2012.pdf), [range-aware cache management](https://patents.google.com/patent/US6226715B1/en), MRU scans and reuse-distance policies. Novelty is open.

## Stronger controls and limits, 07:44 UTC

The priority rule collides with [UBM](https://www.openu.ac.il/home/wiseman/2os/lru/ubm.pdf), [PCC](https://www.usenix.org/legacy/publications/library/proceedings/osdi04/tech/full_papers/gnaidy/gnaidy_html/index.html) and [cyclic channel hardware](https://patents.google.com/patent/US5761716A/en). [RACE](https://cse.unl.edu/~jiang/papers/IEEE-TC-V57-No1-Paper.pdf) also combines program context with contiguous range detection. The source [historical Pin tracer](https://github.com/ChampSim/ChampSim/blob/df326b64bf23e14bd2fc2a86ab307a95e929764b/tracer/pin/champsim_tracer.cpp#L107) has a 32-bit address conversion consistent with these observations. DPC4 provenance for these specific images remains unconfirmed.

```sh
make serial flow
python3 serial.py first.csv > serial1.check.csv
python3 serial.py second.csv > serial2.check.csv
set -- clip whisper stable-diffusion.cpp-sd stable-diffusion.cpp-v2 vit.cpp-large
python3 flow.py first.csv "$@" > flow1.check.csv
COMPARE=1 python3 flow.py first.csv "$@" > compare1.check.csv
COMPARE=1 WIDTH=64 python3 flow.py first.csv "$@" > wide1.check.csv
COMPARE=1 python3 flow.py second.csv clip whisper stable-diffusion vit.cpp-large > compare2.check.csv
python3 serial_view.py serial1.csv 32
python3 flow_view.py flow1.csv 32
python3 compare_view.py compare1.csv 32 2 8
```

serial.cpp gives deliberately generous intervals using complete line history. It collapses bursts of touches spaced at most 32 macros apart. Line and PC controls evict longest interval, tie MRU and protect the last 16 macros. A suffix q quantizes intervals to log2 bins. A suffix x retires lines more than 32 macros overdue. These are diagnostic analogues, not replicas of OS buffer managers. span ablates generation and descriptor liveness. spanx applies a crude one-macro-per-line timeout and is not rate-calibrated. At 32 KiB, CLIP / SD2 / Whisper PC expiry gives 27.5 / 227.0 / 45.3 fills per thousand, comparable to 26.2 / 222.2 / 52.0 under the bounded stream sketch. PC without expiry gives 58.7 / 357.7 / 120.5. Removing live owner expiry from the sketch gives 74.3 / 451.8 / 117.7. Group retirement matters. Relative performance over feasible finite alternatives is unproven.

flow.cpp challenges fill timing in an open-loop fixed-pressure replay. Its IPC column is injected macro records per cycle, not measured speed. Addresses issue at that rate with deterministic uniform 0 to J cycle jitter and in-order training delayed 32 cycles unless issuelearn is set. A same-page stride prefetch looks eight PC occurrences ahead when enabled, uses retired knowledge of a stable positive stride 1–4 lines, and drops new prefetch requests at 24 pending lines. Fills take exactly 12 cycles. Concurrent requests for one block coalesce. Counts include demand allocations and prefetch allocations when issued, plus dirty evictions separately. Late-demand events count a nonmerged new demand or a first demand for a pending prefetch. There is no service serialization, OoO window feedback, port contention or hard MSHR cap. peak and overflow expose outstanding counts. Compare columns guard unconsumed prefetches during their first 256 local cache events. The unlimited temporal baselines use retired per-line ghosts, sharing the current line interval estimate across all touching PCs, and optional period+32 expiry from the last request. Intervals and ages use macro time. The PC and ETA names denote families of sensitivity controls.

At four injected records per cycle with 12-cycle jitter and stride prefetch, training in issue order instead of delayed order reduces dual-stream classification to 1.5% for SD1 and 18.0% SD2. SD2 peaks at 46 pending lines. At 32 KiB the unguarded policy reduces SD1 allocations 250.1 to 210.6 but increases late-demand events 65.6 to 77.1 per thousand. Prefetch-use protection changes these to 187.6 and 49.8.

At two records per cycle, jitter eight, at most 32 outstanding, 32 KiB, prefetch enabled, transfers per thousand follow. The full 64-byte stress assumes width 64 for every access, uses head references only for training and charges all crossed lines.

| First phase | LRU | Guarded ring | Guarded PC expiry | Guarded ring with width 64 |
| --- | ---: | ---: | ---: | ---: |
| CLIP | 63.9 | 30.2 | 30.8 | 31.5 |
| SD v1.4 | 250.1 | 184.5 | 180.9 | 184.6 |
| SD v2.1 | 295.6 | 250.5 | 251.7 | 261.2 |
| ViT large | 66.6 | 60.9 | 60.0 | 61.8 |
| Whisper | 117.7 | 62.7 | 56.5 | 66.3 |

Second-index cases broadly preserve the gap to LRU but seldom show clear gains over the generous period controls. ../../literature/ai_overlap.csv and sibling source checks identify near-identical hot kernels across many model labels. Independent validation in ../../interactions/inference found much smaller gains on optimized XNNPACK. Preserve as a workload and policy challenge, deprioritize as a general contribution. No evidence of speedup, validated novelty, or broad generalization.
