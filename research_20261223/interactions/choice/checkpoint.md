# AArch64 selects and periodic positions

23 December 2026. Native controls on the team's Apple M5 with clang -O3 and standard steady-clock timing. No user interaction, frequency changes or core pinning. Keep as a performance observation. [Earlier M5 measurements](https://github.com/useless-husband/m5-uarch) already reported differences between CSEL and CSINC for an unused-input chain with constant predicate. Apple's [biased conditional instruction prediction patent](https://patents.google.com/patent/US20250036415A1/en) covers both instructions. Neither patents nor our timing identify the implementation here.

    clang++ -O3 -std=c++20 -Wall choice/loop.cc choice/loop.S -o choice/loop.tmp
    choice/loop.tmp > choice/initial.csv
    choice/loop.tmp 23 32768 5591 > choice/repeat.csv
    for p in 0 1 ; do choice/loop.tmp 31 32768 8812 $p > choice/sticky$p.csv ; done
    for p in 3 5 6 7 ; do choice/loop.tmp 23 16384 $((777+p)) $p > choice/sticky$p.csv ; done
    python3 choice/report.py
    python3 choice/sticky.py
    clang++ -O3 -std=c++20 -Wall choice/leb.cc choice/leb.S -o choice/leb.tmp
    for p in {0..10} ; do choice/leb.tmp $p 32768 $((711+p)) > choice/leb$p.csv ; done
    for p in 9 3 2 6 4 7 8 10 ; do choice/leb.tmp $p 65536 $((3381+p)) > choice/again$p.csv ; done
    python3 choice/leb_report.py
    python3 choice/leb_report.py again
    python3 choice/trio.py
    python3 choice/trio.py 7752
    python3 choice/trio_report.py

## Matched integer recurrence

A 12-MADD chain feeds a masked comparison and chooses n or n+1. All implementations produce the same two checksums and execute the chain. Every iteration changes n. A paired independent flag comparator bypasses the chain, preserving both sums. 23 randomized rounds, four phases each, 16k or 32k iterations, interleaving eight direction streams at each static site. The dependent CSEL, operand-reversed CSEL, CSINC and ADC have fourth-phase medians near 11.44 ns per item. Independent flags give ~1.74 ns. The branch varies with direction pattern and warmup.

In separate constant direction processes, 31 × four samples, 32k iterations each, dependent CSEL falls below 5 ns/item in 104 or 64 of 124 calls and reversed CSEL in 124 or 44. CSINC and ADC never reach that band. Runs cluster, so these counts are descriptive. With even one inversion per 16,384 iterations, none of 92 separate calls per CSEL form fall below 5 ns. Mixed and sticky runs used identical source assembly. The optional fixed-pattern mask was added after initial and repeat, making exact binary placement a limitation. Standard loop timings do not identify a predictor or distinguish variation in core scheduling.

## Synthetic one/two-byte unsigned LEB128

Positive-looking unrolling effects depend on both choices and addresses. Sum valid encoded integers and count bytes. The 16-bit read needs one extra padding byte. U1/2/4 unrolling. Fourth-phase medians over 23 randomized rounds. Each group has different payload, with four consecutive decoder repetitions. On 65,536 values, median ns per item at U1→U2 are as follows.

|Widths|CSEL|CINC|Bit extract + add|Branch|
|---|---:|---:|---:|---:|
|Random (4)|1.569→1.570|1.569→1.570|1.455→1.458|1.852→1.644|
|Randomly ordered one short and one long pair (6)|1.569→1.046|1.570→1.053|1.456→0.980|1.032→1.029|
|Random pairs of two equal widths (7)|1.570→1.570|1.570→1.570|1.455→1.458|1.174→0.905|
|Short first then random second (8)|1.569→0.882|1.569→1.570|1.455→1.458|1.178→1.286|
|Alternating (2)|1.614→0.388|1.616→0.800|1.499→0.765|0.462→0.410|

Pattern 6 has constant pair stride and no stable choice. Pattern 8 has a fixed first choice but variable stride. Pattern 2 has both. The separate 32,768 run reproduces shape 6 strongly, while shape 8 is bimodal and much less stable. Branch timing on random inputs improves when the same data repeat, so do not mistake the fourth phase for cold input latency. No mechanism or independence claim.

## Structured variable-width records from real graph data

trio.cc takes the first 262,144 directed edges of each of the three [SNAP inputs](../merge/graphs.csv) and checks hashes. Densely relabel by sorted endpoint rank and sort pairs. Encode source deltas and within-list destination deltas, resetting previous destination on a source change. Each delta fits at most three bytes. Sum all deltas and count exact bytes, with three bytes of padding. This is a controlled decoder using real values, not a graph application timing. First-field maxima 31/3/46 make the first width constant on cit-HepPh, Pokec and web-Stanford. Second fields vary. Independent processes for each graph and seed, 25 shuffled rounds after two warmups, one decode per measurement.

For seed 7752, CSEL/CINC median paired time at unroll 1 is 1.116× on all three and falls to 0.658× at unroll 2. The second ordering gives 0.664/0.841/0.662× at unroll 2 with only 14 of 25 Pokec wins. Ordinary branches beat either branchless variant at unroll 2 in median time on all three datasets in both runs. Specializing the first field to one byte beats general branches too. This makes a new dedicated intervention difficult to justify. Rankings depend on the aggregate loop shape and concurrent host load. Preserve the observation and pivot.
