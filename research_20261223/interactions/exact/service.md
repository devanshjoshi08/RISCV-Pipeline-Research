# Timing of a pending load as a branch signal

Interpret all numbers as passive exposure on fixed baseline timelines. This is not evidence of speedup. Correction changes issue times and branch histories, younger-path feedback, load timing and future eligibility.

    python3 exact/run.py service signal.csv 0 int_1_0 compress_3_0 int_0_0 web_0_0 infra_5_0 fp_1_0
    python3 exact/run.py service signal_other.csv 0 $(awk -F, '$3=="0" && $4 !~ /^(int_1_0|compress_3_0|int_0_0|web_0_0|infra_5_0|fp_1_0)\.gz$/{gsub(".gz","",$4);print $4}' ../inputs/cbp{,_extra}_windows.csv)
    python3 exact/service.py exact/signal.csv exact/signal_other.csv
    python3 exact/run.py context control.csv 0 int_1_0 int_2_0 int_1_1 int_2_1 int_1_2 int_2_2
    PROFILE=pip python3 exact/run.py context pip.csv 0 int_1_0 int_2_0
    python3 exact/cross.py exact/control.csv exact/pip.csv
    python3 exact/run.py prior prior.csv 0 int_1_0 int_2_0 int_1_2 int_2_2
    python3 exact/prior.py exact/prior.csv
    bash exact/graph.sh
    python3 exact/cross.py exact/graph.csv

Use the [same CBP25 baseline](checkpoint.md). Record one feeder per macro by propagating the dynamically latest tagged scalar-load source through ≤8 ordinary/slow ALU stages, within 128 macros. No feeder selection by service latency. Let F be branch prediction and I feeder issue. At max(F+4,I+D), require both still pending. Flip original direction if ≥2/3 of ≥8 earlier labels for a key had wrong base predictions. Key includes branch PC, base direction and optional load PC plus suffix. Each combination is a separate experiment. Labels at execution+1 or retirement+1. Charge two cycles to redirect, count remaining baseline branch execution time if right, debit the same plus eight if newly wrong, cancel if the branch would already have resolved. Unbounded tables, perfect lookup of ancestor identity, no contention. No target verification, false-path effects or proof of exposed retirement. Trigger needs clock status and correct-path history of prior predictions. Stage eligibility is query-time only. Hindsight support columns subtract 8 also on canceled false actions and omit small keys so are diagnostics only.

Pilot six windows selected D=17 and 4 directions of history, with both PCs. Net proxy +0.341% of ROI clocks, falling to +0.027% without int_1_0. Of 22 remaining windows +0.200%, or +0.013% without int_2_0. Both int samples run the same code. With retirement-only labels the six int windows yield +1.90, +1.54, +2.11, +1.13, +2.48, +0.40%. Merely gating at issue+17 when the branch remains unresolved gives +0.19..0.39%. Fixed F+17,25,28,40,67 usually weak. PIP replay of two windows gives +1.73 and +1.57%, measured on the local PIP and current warmed predictor. Only these controls exclude younger execution feedback absent on wrong paths. The source campaigns predate the GPR-pair mapping audit and may misplace split memory operands.

One site dominates. PC …eefc compares a proposed graph distance with the 4B scalar at …eef0. In int_1_0 all 1,396 sentinel-valued loads among 2,855 tested at D=2 have unseen start addresses and NT outcomes. An earlier label of any matching retired access at the word address known before I+2 gives +2.42% using the same rule starting then, line-level +2.02%, prior store only +1.05%. Corresponding int_2_0 +1.91, +1.54, +0.16%. Exact membership is unbounded. See [ABC](https://hzhou.wordpress.ncsu.edu/files/2022/12/hpca08_ieee.pdf) and [Prodigy](https://tnm.engin.umich.edu/wp-content/uploads/sites/353/2021/02/2021.2.ProdigyHPCA..pdf).

A separate x86 fixed-graph surrogate uses [byte-addressed GPR alias controls](../aliases/checkpoint.md) and event timing in x86.inc with immediate TAGE feedback, no width reconstruction, program-order service classes and six-cycle repair plus eight detect stages. GAP-bfs yields +0.179%, below an age-only +0.259%. No other strong transfer on 23 DPC4 prefixes. Several are pure initialization.

## Explicit graph operations

    python3 exact/relax.py initialized.csv 1:16:1 1:4:1 0:4:1
    ONLY=web ROOT_INDEX=0 python3 exact/relax.py web0.csv 1:16:1 1:4:1 0:4:1
    ONLY=web ROOT_INDEX=1 python3 exact/relax.py web1.csv 1:16:1 1:4:1 0:4:1
    ONLY=soc ADAPT=1 python3 exact/relax.py adaptive.csv 1:16:1 1:4:1 0:4:1
    ONLY=soc python3 exact/relax.py cold.csv 1:16:0 1:4:0 0:4:0
    python3 exact/relax_report.py exact/{initialized,web1,adaptive,cold}.csv

Directed [SNAP files and hashes](../merge/graphs.csv), compact vertex IDs in increasing ID order, remove self edges, source of highest out-degree. Web-Stanford reached only 1,118 edges, then 54 from vertex 0. Use vertex 1 as the first small ID clearing the 20k warmup. SSSP uses deterministic hash weights 1..255 and binary heap, BFS FIFO with unit weights. Simulate up to 1.2M tested edges. Explicit CSR, heap/queue, one-time distance initialization and distance touches in serial demand order, no merging or prefetch. Independent 8-way LRU at 512KiB, 4MiB and 32MiB. TAGE sees only relaxation branches with immediate labels. Separate 32-key counters with immediate correct feedback on every edge, ADAPT halves counts at 64 examples. 2,048 direct tags and two 64k-bit Bloom banks approximate whether this vertex has ever been tested. Prior result alone called abc is a loose baseline. Labels and service information ideal. No timing interpretation.

On Pokec SSSP with 16B records, 43,368 misses at 32MiB, 42,464 updates, +15,402 net flips, below simple always-update +15,530 on the same set. Packing to 4B leaves 316 misses, and the intervention shrinks to +36. **Without initialization** the 4B test would report 69,207 misses and +5,301 net. At 4MiB packed, SSSP +2,842 vs +41,633 exact seen, and BFS +18,020 vs +65,854 exact seen. Web-Stanford 4MiB packed +2,160 vs +4,005 for SSSP, +939 vs +2,746 for BFS. Exact seen assumes a free visited bitmap and deliberately ignores initialization touches. With only a 16KiB Bloom filter, BFS +1,691 and +901 on those miss populations. These graph-specific effects warrant no general predictor claim.
