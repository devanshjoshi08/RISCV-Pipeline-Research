# Demand miss clustering

2026-12-23. Park this direction. More concurrent line requests than 16 help on some streams. Almost all the gain from 8-line regions is available by grouping pairs, and pressure on irregular accesses remains. [Agarwal, 2017, §5.2.2.3](https://backend.production.deepblue-documents.lib.umich.edu/server/api/core/bitstreams/4c17db44-2070-4d02-b142-cd9d7a999ee7/content#page=86) already tracks multiple subblocks, mask updates and multiple responses with one GPU MSHR. [DynaBurst §III](https://www.epfl.ch/labs/lap/wp-content/uploads/2020/03/AsiaticiSep19_DynaBurstDynamicallyAssemblyingDramBurstsOverAMultitudeOfRandomAccesses_FPL19.pdf) groups for burst transfers. CPU pressure, resource and prefetch controls include [MORIA](https://www.pure.ed.ac.uk/ws/portalfiles/portal/691486079/VemmouDaglisMICRO2026MORIA.pdf) and [NOMAD](https://webs.um.es/aros/papers/pdfs/ssingh-micro26.pdf).

The probe tracks independent 64 B lines indexed by aligned regions, with no extra requests, gathering delays or forced synchronized responses. Underlying state for up to 48 independently outstanding line requests is free beyond 16 region tags and masks, an optimistic coverage experiment. The banked case splits tags equally over four XOR-mapped banks with no search port charge. A pair or eight refers to lines per region.

|Windows|Flat 24|Flat 48|16 pairs|16 × eight|16 banked singles|16 banked × eight|
|---|---:|---:|---:|---:|---:|---:|
|20 SPEC17|+0.232%|+0.313%|+0.068%|+0.077%|−1.481%|−0.419%|
|23 Graph|+0.552%|+0.571%|+0.309%|+0.323%|−0.682%|−0.162%|
|9 selected SPEC17 stress|+2.422%|+3.316%|+1.150%|+1.212%|−4.438%|−0.790%|
|9 selected Graph stress|+5.300%|+8.599%|+7.853%|+8.078%|−1.465%|+6.856%|

Geometric mean of flat 16 cycles divided by model cycles minus one. No weighting or generalization beyond the specific windows. Stress intervals overlap the first samples. In the narrowed graph stress sample Ligra PageRank alone shows +97.85% with four-line regions, +94.72% with pairs and +97.85% with 32 ordinary entries. The entire 600k measured interval executes exactly nine PCs. All three load PCs have constant stride 0 or +16 B, and the store PC strides +16 B. More realistic stream prefetch, store and bandwidth controls are needed before interpreting that outlier. Conversely, cactuBSSN stress averages only 1.02 lines per active eight-line tag, gaining +0.39% against +20.16% with 48 flat tags.

## Reproduction

Use the checked SPEC17 and DPC4 prefix manifests. Requires the same CBP header and libraries as the interactions Makefile. Run within this directory. Each trace launches a fresh process because the TAGE-SC-L setup method does not reset trained state. A trial reusing the same process for both reference and modified readers failed this check on lbm. The reference now runs separately. Untouched reader and tagged variant were compared on the six specified inputs. All 60 output rows also matched earlier results. One line per tag with a 48-line pool reproduces fixed 16 cycles on all tests.
 
    python3 scan.py spec prescreen.csv
    python3 scan.py Graph graph.csv
    EXTEND=1 python3 scan.py spec stretch.csv --dram 270 --rob 576 --total 900000 --warm 300000 --match bwaves cactu mcf lbm wrf cam4 pop2 fotonik roms
    EXTEND=1 python3 scan.py Graph graph_stretch.csv --dram 270 --rob 576 --total 900000 --warm 300000 --match danisch Components PageRank Triangle Bellman
    CHECK=1 python3 scan.py spec check.csv --match cactu lbm cam4 pop2
    CHECK=1 python3 scan.py Graph check_graph.csv --match danisch_edge PageRank.com
    python3 report.py prescreen.csv graph.csv stretch.csv graph_stretch.csv
    python3 stream.py

The temporary hooks use the [frozen response simulator](../../interactions/pre_sector_fill26.hh) with its issue DAG, 6-wide dispatch/retire, 3 load lanes, 320 ROB, L1/2/LLC/DRAM latencies 4/12/36/180, unconditional fill broadcast and one returning line per cycle. First sample 100k warm + 350k measured. No wrong path, prefetch or RFO. Virtual-address tags. Width unknown, use a single byte at the traced address and keep the first read per instruction. Extra read count was zero. Conditional branches are inferred from register conventions, and TAGE sees resolved outcomes immediately in program order. Ignore absolute IPC. Some graph windows have no demand misses. No inference on store misses, area, bandwidth or realistic server MSHR pressure.

## Secondary waiters

Follow-up for the memory lane. [Wong, Betz and Rose](https://www.stuffedcow.net/files/memsys-trets.pdf#page=8) store only the primary in each MSHR and use a generic replay scheduler for secondary misses, stalling when replay fills. [Batten et al.](https://scale.eecs.berkeley.edu/papers/vpf-micro2004-slides-notes.pdf#page=27) allocate replay entries inside vector miss handling. [XiangShan RTL](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/mem/lsqueue/LoadQueueReplay.scala#L964-L1021) enables immediate retry on MSHR denial. Accepted misses remember MSHR ID in the load replay queue and [wake on matching hint or fill](https://github.com/OpenXiangShan/XiangShan/blob/1b10e2b03539c004eadbf8e69a580e8c5169ddd9/src/main/scala/xiangshan/mem/lsqueue/LoadQueueReplay.scala#L503-L572). [US20180095893A1](https://patents.google.com/patent/US20180095893A1/en) proposes prefetch on replay queue pressure while retaining the issue queue operation. These precedents motivate bandwidth-charged primary-only and variable-target replay baselines.
