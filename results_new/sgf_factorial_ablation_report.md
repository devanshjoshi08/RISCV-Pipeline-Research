# SGF factorial ablation

Source measurements: `results_new/sgf_factorial_ablation.csv`.  This report analyzes the completed Icarus matrix only; it does not estimate unmeasured predictor behavior.

## Experimental cells

| Variant | Prediction history | PHT training index | Status |
|---|---|---|---|
| A | Resolved/non-speculative GHR | Live resolution-time GHR | Canonical legacy baseline |
| B | Resolved/non-speculative GHR | Prediction-time checkpoint | Checkpoint-corrected baseline |
| C | Speculative GHR with current recovery | Live resolution-time GHR | Speculative-history plus live-training variant |
| D | Speculative GHR with current recovery | Prediction-time checkpoint | Canonical current SGF, `CONF_FILTER=0` |

## Result

The combined A→D speedup reproduces the existing result: 1.757% at six stages, 1.682% at seven stages, and 1.533% at eight stages.  The balanced checkpointed-training main effect is 1.072%, 1.018%, and 0.957%, respectively; the balanced speculative-history main effect is 0.677%, 0.658%, and 0.571%.  On the log-speedup scale this assigns about 61–63% of the diagonal A→D gain to training-index checkpointing and 37–39% to prediction-history freshness.

Speculative history remains suite-positive with training held fixed, but the B→D effect is only 0.127%, 0.231%, and 0.198%, with workload regressions in three, three, and four of ten workloads.  The interaction is negative at -1.090%, -0.846%, and -0.740%: the mechanisms partly substitute for one another.  The current gain is therefore driven primarily by checkpoint-corrected PHT training, with a smaller positive speculative-history contribution, rather than positive synergy between the two.

## Validation evidence

The primary matrix contains 120 rows: ten frozen workloads × three stages × four variants. For each of the 30 workload/stage groups, the CSV marks retired instructions, conditional branches, and the result word as matched across all four variants.  All 30 A rows and all 30 D rows are marked as exact canonical reproductions.  The analyzer recomputed CPI, MPKI, and misprediction rate from the integer counters and rejected any disagreement with the stored six-decimal values.

The practical Icarus/Verilator cross-check covers 48 paired configurations: bench_branch_heavy, coremark, crc32, huffbench × three stages × four variants.  Cycles, retired instructions, conditional branches, mispredictions, and checksum match exactly in every pair.  The paired evidence is in `results_new/sgf_factorial_artifacts/simulator_crosscheck.csv`.

All four cells use PHT64, a six-bit GHR, two-bit saturating counters initialized to `01`, BTB32, RAS4, and the same benchmark images.  A and D compile the unmodified canonical predictors and tops.  B and C reuse the existing checkpoint-carrying top and differ only in prediction-history and training-index selection; no pipeline stage or branch population changed.  Although the two canonical predictor sources express RAS push/flush priority differently, the integrated tops suppress the ID-stage RAS push whenever the same flush occurs, so no simultaneous push/restore event reaches any cell.

Speedup is `cycles_left / cycles_right`; positive percentages mean the right-hand variant is faster.  CPI, miss, and MPKI reductions use `(left - right) / left`.  Full-suite speedup is the equal-workload geometric mean of the ten cycle ratios.

## 6-stage results

### Raw per-workload metrics

| Workload | A: legacy baseline | B: checkpoint-corrected baseline | C: speculative history + live training | D: current SGF | Result word |
|---|---|---|---|---|---|
| aha-mont64 | 5,606,583 cyc; 4,453,858 inst; 512,593 br; 139,739 miss; CPI 1.258815; MPKI 31.374822 | 5,541,375 cyc; 4,453,858 inst; 512,593 br; 118,003 miss; CPI 1.244174; MPKI 26.494558 | 5,547,036 cyc; 4,453,858 inst; 512,593 br; 119,890 miss; CPI 1.245445; MPKI 26.918236 | 5,534,298 cyc; 4,453,858 inst; 512,593 br; 115,644 miss; CPI 1.242585; MPKI 25.964905 | `0x00000001` |
| bench_branch_heavy | 13,520 cyc; 7,106 inst; 2,013 br; 686 miss; CPI 1.902618; MPKI 96.538137 | 13,049 cyc; 7,106 inst; 2,013 br; 529 miss; CPI 1.836335; MPKI 74.444132 | 13,094 cyc; 7,106 inst; 2,013 br; 544 miss; CPI 1.842668; MPKI 76.555024 | 13,088 cyc; 7,106 inst; 2,013 br; 542 miss; CPI 1.841824; MPKI 76.273572 | `0x00000361` |
| coremark | 5,310,372 cyc; 2,893,145 inst; 719,810 br; 154,077 miss; CPI 1.835502; MPKI 53.255886 | 5,207,598 cyc; 2,893,145 inst; 719,810 br; 119,819 miss; CPI 1.799978; MPKI 41.414793 | 5,255,097 cyc; 2,893,145 inst; 719,810 br; 135,652 miss; CPI 1.816396; MPKI 46.887384 | 5,152,395 cyc; 2,893,145 inst; 719,810 br; 101,418 miss; CPI 1.780898; MPKI 35.054586 | `0x0000000a` |
| crc32 | 5,578,969 cyc; 4,008,648 inst; 174,591 br; 344 miss; CPI 1.391733; MPKI 0.085814 | 5,579,470 cyc; 4,008,648 inst; 174,591 br; 511 miss; CPI 1.391858; MPKI 0.127474 | 5,578,969 cyc; 4,008,648 inst; 174,591 br; 344 miss; CPI 1.391733; MPKI 0.085814 | 5,579,470 cyc; 4,008,648 inst; 174,591 br; 511 miss; CPI 1.391858; MPKI 0.127474 | `0x00000001` |
| edn | 4,961,349 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.669068; MPKI 3.516200 | 4,961,349 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.669068; MPKI 3.516200 | 4,961,592 cyc; 2,972,527 inst; 338,986 br; 10,533 miss; CPI 1.669150; MPKI 3.543450 | 4,961,349 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.669068; MPKI 3.516200 | `0x00000001` |
| huffbench | 3,912,237 cyc; 2,098,752 inst; 638,859 br; 191,088 miss; CPI 1.864078; MPKI 91.048394 | 3,655,698 cyc; 2,098,752 inst; 638,859 br; 105,575 miss; CPI 1.741844; MPKI 50.303704 | 3,685,785 cyc; 2,098,752 inst; 638,859 br; 115,604 miss; CPI 1.756179; MPKI 55.082258 | 3,668,682 cyc; 2,098,752 inst; 638,859 br; 109,903 miss; CPI 1.748030; MPKI 52.365882 | `0x00000000` |
| matmult-int | 4,969,546 cyc; 3,092,573 inst; 453,376 br; 16,653 miss; CPI 1.606929; MPKI 5.384837 | 4,969,327 cyc; 3,092,573 inst; 453,376 br; 16,580 miss; CPI 1.606858; MPKI 5.361232 | 4,969,774 cyc; 3,092,573 inst; 453,376 br; 16,729 miss; CPI 1.607003; MPKI 5.409412 | 4,969,330 cyc; 3,092,573 inst; 453,376 br; 16,581 miss; CPI 1.606859; MPKI 5.361555 | `0x00000000` |
| nettle-aes | 5,267,277 cyc; 4,251,052 inst; 69,541 br; 9,123 miss; CPI 1.239053; MPKI 2.146057 | 5,261,352 cyc; 4,251,052 inst; 69,541 br; 7,148 miss; CPI 1.237659; MPKI 1.681466 | 5,274,291 cyc; 4,251,052 inst; 69,541 br; 11,461 miss; CPI 1.240703; MPKI 2.696039 | 5,261,016 cyc; 4,251,052 inst; 69,541 br; 7,036 miss; CPI 1.237580; MPKI 1.655120 | `0x00000000` |
| sglib-combined | 4,520,538 cyc; 2,431,970 inst; 607,229 br; 175,477 miss; CPI 1.858797; MPKI 72.154262 | 4,425,435 cyc; 2,431,970 inst; 607,229 br; 143,776 miss; CPI 1.819691; MPKI 59.119150 | 4,451,010 cyc; 2,431,970 inst; 607,229 br; 152,301 miss; CPI 1.830208; MPKI 62.624539 | 4,414,185 cyc; 2,431,970 inst; 607,229 br; 140,026 miss; CPI 1.815066; MPKI 57.577191 | `0x00000000` |
| statemate | 4,335,743 cyc; 3,160,225 inst; 376,291 br; 69,933 miss; CPI 1.371973; MPKI 22.129121 | 4,315,763 cyc; 3,160,225 inst; 376,291 br; 63,273 miss; CPI 1.365651; MPKI 20.021676 | 4,355,714 cyc; 3,160,225 inst; 376,291 br; 76,590 miss; CPI 1.378292; MPKI 24.235616 | 4,295,825 cyc; 3,160,225 inst; 376,291 br; 56,627 miss; CPI 1.359342; MPKI 17.918661 | `0x00000000` |

### A → B: Checkpointed training alone

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,606,583 → 5,541,375 | 1.258815 → 1.244174 | 512,593 → 512,593 | 139,739 → 118,003 | 31.374822 → 26.494558 | 1.177% | 1.163% | 15.555% | 15.555% |
| bench_branch_heavy | 13,520 → 13,049 | 1.902618 → 1.836335 | 2,013 → 2,013 | 686 → 529 | 96.538137 → 74.444132 | 3.609% | 3.484% | 22.886% | 22.886% |
| coremark | 5,310,372 → 5,207,598 | 1.835502 → 1.799978 | 719,810 → 719,810 | 154,077 → 119,819 | 53.255886 → 41.414793 | 1.974% | 1.935% | 22.234% | 22.234% |
| crc32 | 5,578,969 → 5,579,470 | 1.391733 → 1.391858 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.009% | -0.009% | -48.547% | -48.547% |
| edn | 4,961,349 → 4,961,349 | 1.669068 → 1.669068 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 3,912,237 → 3,655,698 | 1.864078 → 1.741844 | 638,859 → 638,859 | 191,088 → 105,575 | 91.048394 → 50.303704 | 7.018% | 6.557% | 44.751% | 44.751% |
| matmult-int | 4,969,546 → 4,969,327 | 1.606929 → 1.606858 | 453,376 → 453,376 | 16,653 → 16,580 | 5.384837 → 5.361232 | 0.004% | 0.004% | 0.438% | 0.438% |
| nettle-aes | 5,267,277 → 5,261,352 | 1.239053 → 1.237659 | 69,541 → 69,541 | 9,123 → 7,148 | 2.146057 → 1.681466 | 0.113% | 0.112% | 21.649% | 21.649% |
| sglib-combined | 4,520,538 → 4,425,435 | 1.858797 → 1.819691 | 607,229 → 607,229 | 175,477 → 143,776 | 72.154262 → 59.119150 | 2.149% | 2.104% | 18.066% | 18.066% |
| statemate | 4,335,743 → 4,315,763 | 1.371973 → 1.365651 | 376,291 → 376,291 | 69,933 → 63,273 | 22.129121 → 20.021676 | 0.463% | 0.461% | 9.523% | 9.523% |

### B → D: Speculative-history freshness with checkpointed training

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,541,375 → 5,534,298 | 1.244174 → 1.242585 | 512,593 → 512,593 | 118,003 → 115,644 | 26.494558 → 25.964905 | 0.128% | 0.128% | 1.999% | 1.999% |
| bench_branch_heavy | 13,049 → 13,088 | 1.836335 → 1.841824 | 2,013 → 2,013 | 529 → 542 | 74.444132 → 76.273572 | -0.298% | -0.299% | -2.457% | -2.457% |
| coremark | 5,207,598 → 5,152,395 | 1.799978 → 1.780898 | 719,810 → 719,810 | 119,819 → 101,418 | 41.414793 → 35.054586 | 1.071% | 1.060% | 15.357% | 15.357% |
| crc32 | 5,579,470 → 5,579,470 | 1.391858 → 1.391858 | 174,591 → 174,591 | 511 → 511 | 0.127474 → 0.127474 | 0.000% | 0.000% | 0.000% | 0.000% |
| edn | 4,961,349 → 4,961,349 | 1.669068 → 1.669068 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 3,655,698 → 3,668,682 | 1.741844 → 1.748030 | 638,859 → 638,859 | 105,575 → 109,903 | 50.303704 → 52.365882 | -0.354% | -0.355% | -4.099% | -4.099% |
| matmult-int | 4,969,327 → 4,969,330 | 1.606858 → 1.606859 | 453,376 → 453,376 | 16,580 → 16,581 | 5.361232 → 5.361555 | -0.000% | -0.000% | -0.006% | -0.006% |
| nettle-aes | 5,261,352 → 5,261,016 | 1.237659 → 1.237580 | 69,541 → 69,541 | 7,148 → 7,036 | 1.681466 → 1.655120 | 0.006% | 0.006% | 1.567% | 1.567% |
| sglib-combined | 4,425,435 → 4,414,185 | 1.819691 → 1.815066 | 607,229 → 607,229 | 143,776 → 140,026 | 59.119150 → 57.577191 | 0.255% | 0.254% | 2.608% | 2.608% |
| statemate | 4,315,763 → 4,295,825 | 1.365651 → 1.359342 | 376,291 → 376,291 | 63,273 → 56,627 | 20.021676 → 17.918661 | 0.464% | 0.462% | 10.504% | 10.504% |

### A → C: Speculative history with live training

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,606,583 → 5,547,036 | 1.258815 → 1.245445 | 512,593 → 512,593 | 139,739 → 119,890 | 31.374822 → 26.918236 | 1.073% | 1.062% | 14.204% | 14.204% |
| bench_branch_heavy | 13,520 → 13,094 | 1.902618 → 1.842668 | 2,013 → 2,013 | 686 → 544 | 96.538137 → 76.555024 | 3.253% | 3.151% | 20.700% | 20.700% |
| coremark | 5,310,372 → 5,255,097 | 1.835502 → 1.816396 | 719,810 → 719,810 | 154,077 → 135,652 | 53.255886 → 46.887384 | 1.052% | 1.041% | 11.958% | 11.958% |
| crc32 | 5,578,969 → 5,578,969 | 1.391733 → 1.391733 | 174,591 → 174,591 | 344 → 344 | 0.085814 → 0.085814 | 0.000% | 0.000% | 0.000% | 0.000% |
| edn | 4,961,349 → 4,961,592 | 1.669068 → 1.669150 | 338,986 → 338,986 | 10,452 → 10,533 | 3.516200 → 3.543450 | -0.005% | -0.005% | -0.775% | -0.775% |
| huffbench | 3,912,237 → 3,685,785 | 1.864078 → 1.756179 | 638,859 → 638,859 | 191,088 → 115,604 | 91.048394 → 55.082258 | 6.144% | 5.788% | 39.502% | 39.502% |
| matmult-int | 4,969,546 → 4,969,774 | 1.606929 → 1.607003 | 453,376 → 453,376 | 16,653 → 16,729 | 5.384837 → 5.409412 | -0.005% | -0.005% | -0.456% | -0.456% |
| nettle-aes | 5,267,277 → 5,274,291 | 1.239053 → 1.240703 | 69,541 → 69,541 | 9,123 → 11,461 | 2.146057 → 2.696039 | -0.133% | -0.133% | -25.628% | -25.628% |
| sglib-combined | 4,520,538 → 4,451,010 | 1.858797 → 1.830208 | 607,229 → 607,229 | 175,477 → 152,301 | 72.154262 → 62.624539 | 1.562% | 1.538% | 13.207% | 13.207% |
| statemate | 4,335,743 → 4,355,714 | 1.371973 → 1.378292 | 376,291 → 376,291 | 69,933 → 76,590 | 22.129121 → 24.235616 | -0.459% | -0.461% | -9.519% | -9.519% |

### C → D: Checkpointed training with speculative history

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,547,036 → 5,534,298 | 1.245445 → 1.242585 | 512,593 → 512,593 | 119,890 → 115,644 | 26.918236 → 25.964905 | 0.230% | 0.230% | 3.542% | 3.542% |
| bench_branch_heavy | 13,094 → 13,088 | 1.842668 → 1.841824 | 2,013 → 2,013 | 544 → 542 | 76.555024 → 76.273572 | 0.046% | 0.046% | 0.368% | 0.368% |
| coremark | 5,255,097 → 5,152,395 | 1.816396 → 1.780898 | 719,810 → 719,810 | 135,652 → 101,418 | 46.887384 → 35.054586 | 1.993% | 1.954% | 25.237% | 25.237% |
| crc32 | 5,578,969 → 5,579,470 | 1.391733 → 1.391858 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.009% | -0.009% | -48.547% | -48.547% |
| edn | 4,961,592 → 4,961,349 | 1.669150 → 1.669068 | 338,986 → 338,986 | 10,533 → 10,452 | 3.543450 → 3.516200 | 0.005% | 0.005% | 0.769% | 0.769% |
| huffbench | 3,685,785 → 3,668,682 | 1.756179 → 1.748030 | 638,859 → 638,859 | 115,604 → 109,903 | 55.082258 → 52.365882 | 0.466% | 0.464% | 4.931% | 4.931% |
| matmult-int | 4,969,774 → 4,969,330 | 1.607003 → 1.606859 | 453,376 → 453,376 | 16,729 → 16,581 | 5.409412 → 5.361555 | 0.009% | 0.009% | 0.885% | 0.885% |
| nettle-aes | 5,274,291 → 5,261,016 | 1.240703 → 1.237580 | 69,541 → 69,541 | 11,461 → 7,036 | 2.696039 → 1.655120 | 0.252% | 0.252% | 38.609% | 38.609% |
| sglib-combined | 4,451,010 → 4,414,185 | 1.830208 → 1.815066 | 607,229 → 607,229 | 152,301 → 140,026 | 62.624539 → 57.577191 | 0.834% | 0.827% | 8.060% | 8.060% |
| statemate | 4,355,714 → 4,295,825 | 1.378292 → 1.359342 | 376,291 → 376,291 | 76,590 → 56,627 | 24.235616 → 17.918661 | 1.394% | 1.375% | 26.065% | 26.065% |

### A → D: Combined current-SGF result

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,606,583 → 5,534,298 | 1.258815 → 1.242585 | 512,593 → 512,593 | 139,739 → 115,644 | 31.374822 → 25.964905 | 1.306% | 1.289% | 17.243% | 17.243% |
| bench_branch_heavy | 13,520 → 13,088 | 1.902618 → 1.841824 | 2,013 → 2,013 | 686 → 542 | 96.538137 → 76.273572 | 3.301% | 3.195% | 20.991% | 20.991% |
| coremark | 5,310,372 → 5,152,395 | 1.835502 → 1.780898 | 719,810 → 719,810 | 154,077 → 101,418 | 53.255886 → 35.054586 | 3.066% | 2.975% | 34.177% | 34.177% |
| crc32 | 5,578,969 → 5,579,470 | 1.391733 → 1.391858 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.009% | -0.009% | -48.547% | -48.547% |
| edn | 4,961,349 → 4,961,349 | 1.669068 → 1.669068 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 3,912,237 → 3,668,682 | 1.864078 → 1.748030 | 638,859 → 638,859 | 191,088 → 109,903 | 91.048394 → 52.365882 | 6.639% | 6.225% | 42.486% | 42.486% |
| matmult-int | 4,969,546 → 4,969,330 | 1.606929 → 1.606859 | 453,376 → 453,376 | 16,653 → 16,581 | 5.384837 → 5.361555 | 0.004% | 0.004% | 0.432% | 0.432% |
| nettle-aes | 5,267,277 → 5,261,016 | 1.239053 → 1.237580 | 69,541 → 69,541 | 9,123 → 7,036 | 2.146057 → 1.655120 | 0.119% | 0.119% | 22.876% | 22.876% |
| sglib-combined | 4,520,538 → 4,414,185 | 1.858797 → 1.815066 | 607,229 → 607,229 | 175,477 → 140,026 | 72.154262 → 57.577191 | 2.409% | 2.353% | 20.203% | 20.203% |
| statemate | 4,335,743 → 4,295,825 | 1.371973 → 1.359342 | 376,291 → 376,291 | 69,933 → 56,627 | 22.129121 → 17.918661 | 0.929% | 0.921% | 19.027% | 19.027% |

### Full-suite geometric-mean comparisons

| Comparison | Geomean speedup | Mean CPI reduction | Mean miss reduction | Mean MPKI reduction | Workload W/T/L |
|---|---:|---:|---:|---:|---:|
| A → B | 1.016279× (1.628%) | 1.581% | 10.656% | 10.656% | 8/1/1 |
| B → D | 1.001265× (0.127%) | 0.126% | 2.547% | 2.547% | 5/2/3 |
| A → C | 1.012301× (1.230%) | 1.198% | 6.319% | 6.319% | 5/1/4 |
| C → D | 1.005200× (0.520%) | 0.515% | 5.992% | 5.992% | 9/0/1 |
| A → D | 1.017565× (1.757%) | 1.707% | 12.889% | 12.889% | 8/1/1 |

### Workload-level factorial effects

| Workload | Speculative main effect | Checkpointed-training main effect | Interaction |
|---|---:|---:|---:|
| aha-mont64 | +0.005978 log (0.600%) | +0.006999 log (0.702%) | -0.009400 log (-0.936%) |
| bench_branch_heavy | +0.014516 log (1.462%) | +0.017958 log (1.812%) | -0.035000 log (-3.439%) |
| coremark | +0.010560 log (1.062%) | +0.019640 log (1.983%) | +0.000194 log (0.019%) |
| crc32 | +0.000000 log (0.000%) | -0.000090 log (-0.009%) | +0.000000 log (0.000%) |
| edn | -0.000024 log (-0.002%) | +0.000024 log (0.002%) | +0.000049 log (0.005%) |
| huffbench | +0.028040 log (2.844%) | +0.036237 log (3.690%) | -0.063171 log (-6.122%) |
| matmult-int | -0.000023 log (-0.002%) | +0.000067 log (0.007%) | +0.000045 log (0.005%) |
| nettle-aes | -0.000633 log (-0.063%) | +0.001823 log (0.182%) | +0.001395 log (0.140%) |
| sglib-combined | +0.009023 log (0.906%) | +0.014785 log (1.489%) | -0.012955 log (-1.287%) |
| statemate | +0.000017 log (0.002%) | +0.009232 log (0.927%) | +0.009226 log (0.927%) |

### Balanced factorial interpretation

| Effect | Log-speedup | Equivalent speedup |
|---|---:|---:|
| Speculative-history prediction main effect | +0.006745 | 1.006768× (0.677%) |
| Checkpointed-training main effect | +0.010668 | 1.010725× (1.072%) |
| Interaction | -0.010962 | 0.989098× (-1.090%) |

The checked identities are `exp(E_S)=sqrt(G(A→C)·G(B→D))`, `exp(E_T)=sqrt(G(A→B)·G(C→D))`, `exp(E_I)=G(B→D)/G(A→C)=G(C→D)/G(A→B)`, and `ln G(A→D)=E_S+E_T`.  All numerical residuals were at most 1e-12.

At 6 stages, the balanced speculative-history main effect is +0.677% and the balanced checkpointed-training main effect is +1.072%.  Checkpointed training has the larger absolute balanced effect.  The interaction is -1.090%, which is the change in one factor's conditional speedup when the other factor is enabled; it is reported separately and is not an additional diagonal term in A→D.

## 7-stage results

### Raw per-workload metrics

| Workload | A: legacy baseline | B: checkpoint-corrected baseline | C: speculative history + live training | D: current SGF | Result word |
|---|---|---|---|---|---|
| aha-mont64 | 5,905,364 cyc; 4,453,858 inst; 512,593 br; 139,739 miss; CPI 1.325899; MPKI 31.374822 | 5,839,684 cyc; 4,453,858 inst; 512,593 br; 118,002 miss; CPI 1.311152; MPKI 26.494334 | 5,849,124 cyc; 4,453,858 inst; 512,593 br; 119,890 miss; CPI 1.313271; MPKI 26.918236 | 5,832,611 cyc; 4,453,858 inst; 512,593 br; 115,644 miss; CPI 1.309564; MPKI 25.964905 | `0x00000001` |
| bench_branch_heavy | 14,515 cyc; 7,106 inst; 2,013 br; 577 miss; CPI 2.042640; MPKI 81.198987 | 14,445 cyc; 7,106 inst; 2,013 br; 549 miss; CPI 2.032789; MPKI 77.258655 | 14,375 cyc; 7,106 inst; 2,013 br; 540 miss; CPI 2.022938; MPKI 75.992119 | 14,352 cyc; 7,106 inst; 2,013 br; 512 miss; CPI 2.019702; MPKI 72.051787 | `0x00000361` |
| coremark | 5,856,929 cyc; 2,893,145 inst; 719,810 br; 147,760 miss; CPI 2.024416; MPKI 51.072449 | 5,737,697 cyc; 2,893,145 inst; 719,810 br; 112,799 miss; CPI 1.983204; MPKI 38.988367 | 5,807,962 cyc; 2,893,145 inst; 719,810 br; 135,652 miss; CPI 2.007491; MPKI 46.887384 | 5,696,997 cyc; 2,893,145 inst; 719,810 br; 101,418 miss; CPI 1.969136; MPKI 35.054586 | `0x0000000a` |
| crc32 | 6,102,235 cyc; 4,008,648 inst; 174,591 br; 344 miss; CPI 1.522268; MPKI 0.085814 | 6,102,737 cyc; 4,008,648 inst; 174,591 br; 511 miss; CPI 1.522393; MPKI 0.127474 | 6,102,235 cyc; 4,008,648 inst; 174,591 br; 344 miss; CPI 1.522268; MPKI 0.085814 | 6,102,737 cyc; 4,008,648 inst; 174,591 br; 511 miss; CPI 1.522393; MPKI 0.127474 | `0x00000001` |
| edn | 5,300,503 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.783164; MPKI 3.516200 | 5,300,503 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.783164; MPKI 3.516200 | 5,300,746 cyc; 2,972,527 inst; 338,986 br; 10,533 miss; CPI 1.783246; MPKI 3.543450 | 5,300,503 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.783164; MPKI 3.516200 | `0x00000001` |
| huffbench | 4,451,076 cyc; 2,098,752 inst; 638,859 br; 191,090 miss; CPI 2.120820; MPKI 91.049347 | 4,109,995 cyc; 2,098,752 inst; 638,859 br; 105,487 miss; CPI 1.958304; MPKI 50.261775 | 4,146,536 cyc; 2,098,752 inst; 638,859 br; 115,604 miss; CPI 1.975715; MPKI 55.082258 | 4,124,149 cyc; 2,098,752 inst; 638,859 br; 109,903 miss; CPI 1.965048; MPKI 52.365882 | `0x00000000` |
| matmult-int | 5,423,045 cyc; 3,092,573 inst; 453,376 br; 16,653 miss; CPI 1.753571; MPKI 5.384837 | 5,422,789 cyc; 3,092,573 inst; 453,376 br; 16,580 miss; CPI 1.753488; MPKI 5.361232 | 5,423,273 cyc; 3,092,573 inst; 453,376 br; 16,729 miss; CPI 1.753644; MPKI 5.409412 | 5,422,792 cyc; 3,092,573 inst; 453,376 br; 16,581 miss; CPI 1.753489; MPKI 5.361555 | `0x00000000` |
| nettle-aes | 5,329,453 cyc; 4,251,052 inst; 69,541 br; 9,123 miss; CPI 1.253679; MPKI 2.146057 | 5,323,452 cyc; 4,251,052 inst; 69,541 br; 7,148 miss; CPI 1.252267; MPKI 1.681466 | 5,330,824 cyc; 4,251,052 inst; 69,541 br; 9,732 miss; CPI 1.254001; MPKI 2.289316 | 5,323,855 cyc; 4,251,052 inst; 69,541 br; 7,233 miss; CPI 1.252362; MPKI 1.701461 | `0x00000000` |
| sglib-combined | 5,009,925 cyc; 2,431,970 inst; 607,229 br; 175,043 miss; CPI 2.060027; MPKI 71.975806 | 4,900,205 cyc; 2,431,970 inst; 607,229 br; 143,435 miss; CPI 2.014912; MPKI 58.978935 | 4,950,401 cyc; 2,431,970 inst; 607,229 br; 159,612 miss; CPI 2.035552; MPKI 65.630744 | 4,873,739 cyc; 2,431,970 inst; 607,229 br; 136,959 miss; CPI 2.004029; MPKI 56.316073 | `0x00000000` |
| statemate | 4,742,011 cyc; 3,160,225 inst; 376,291 br; 73,263 miss; CPI 1.500530; MPKI 23.182843 | 4,722,031 cyc; 3,160,225 inst; 376,291 br; 66,603 miss; CPI 1.494207; MPKI 21.075398 | 4,751,992 cyc; 3,160,225 inst; 376,291 br; 76,590 miss; CPI 1.503688; MPKI 24.235616 | 4,692,103 cyc; 3,160,225 inst; 376,291 br; 56,627 miss; CPI 1.484737; MPKI 17.918661 | `0x00000000` |

### A → B: Checkpointed training alone

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,905,364 → 5,839,684 | 1.325899 → 1.311152 | 512,593 → 512,593 | 139,739 → 118,002 | 31.374822 → 26.494334 | 1.125% | 1.112% | 15.555% | 15.555% |
| bench_branch_heavy | 14,515 → 14,445 | 2.042640 → 2.032789 | 2,013 → 2,013 | 577 → 549 | 81.198987 → 77.258655 | 0.485% | 0.482% | 4.853% | 4.853% |
| coremark | 5,856,929 → 5,737,697 | 2.024416 → 1.983204 | 719,810 → 719,810 | 147,760 → 112,799 | 51.072449 → 38.988367 | 2.078% | 2.036% | 23.661% | 23.661% |
| crc32 | 6,102,235 → 6,102,737 | 1.522268 → 1.522393 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.008% | -0.008% | -48.547% | -48.547% |
| edn | 5,300,503 → 5,300,503 | 1.783164 → 1.783164 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 4,451,076 → 4,109,995 | 2.120820 → 1.958304 | 638,859 → 638,859 | 191,090 → 105,487 | 91.049347 → 50.261775 | 8.299% | 7.663% | 44.797% | 44.797% |
| matmult-int | 5,423,045 → 5,422,789 | 1.753571 → 1.753488 | 453,376 → 453,376 | 16,653 → 16,580 | 5.384837 → 5.361232 | 0.005% | 0.005% | 0.438% | 0.438% |
| nettle-aes | 5,329,453 → 5,323,452 | 1.253679 → 1.252267 | 69,541 → 69,541 | 9,123 → 7,148 | 2.146057 → 1.681466 | 0.113% | 0.113% | 21.649% | 21.649% |
| sglib-combined | 5,009,925 → 4,900,205 | 2.060027 → 2.014912 | 607,229 → 607,229 | 175,043 → 143,435 | 71.975806 → 58.978935 | 2.239% | 2.190% | 18.057% | 18.057% |
| statemate | 4,742,011 → 4,722,031 | 1.500530 → 1.494207 | 376,291 → 376,291 | 73,263 → 66,603 | 23.182843 → 21.075398 | 0.423% | 0.421% | 9.091% | 9.091% |

### B → D: Speculative-history freshness with checkpointed training

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,839,684 → 5,832,611 | 1.311152 → 1.309564 | 512,593 → 512,593 | 118,002 → 115,644 | 26.494334 → 25.964905 | 0.121% | 0.121% | 1.998% | 1.998% |
| bench_branch_heavy | 14,445 → 14,352 | 2.032789 → 2.019702 | 2,013 → 2,013 | 549 → 512 | 77.258655 → 72.051787 | 0.648% | 0.644% | 6.740% | 6.740% |
| coremark | 5,737,697 → 5,696,997 | 1.983204 → 1.969136 | 719,810 → 719,810 | 112,799 → 101,418 | 38.988367 → 35.054586 | 0.714% | 0.709% | 10.090% | 10.090% |
| crc32 | 6,102,737 → 6,102,737 | 1.522393 → 1.522393 | 174,591 → 174,591 | 511 → 511 | 0.127474 → 0.127474 | 0.000% | 0.000% | 0.000% | 0.000% |
| edn | 5,300,503 → 5,300,503 | 1.783164 → 1.783164 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 4,109,995 → 4,124,149 | 1.958304 → 1.965048 | 638,859 → 638,859 | 105,487 → 109,903 | 50.261775 → 52.365882 | -0.343% | -0.344% | -4.186% | -4.186% |
| matmult-int | 5,422,789 → 5,422,792 | 1.753488 → 1.753489 | 453,376 → 453,376 | 16,580 → 16,581 | 5.361232 → 5.361555 | -0.000% | -0.000% | -0.006% | -0.006% |
| nettle-aes | 5,323,452 → 5,323,855 | 1.252267 → 1.252362 | 69,541 → 69,541 | 7,148 → 7,233 | 1.681466 → 1.701461 | -0.008% | -0.008% | -1.189% | -1.189% |
| sglib-combined | 4,900,205 → 4,873,739 | 2.014912 → 2.004029 | 607,229 → 607,229 | 143,435 → 136,959 | 58.978935 → 56.316073 | 0.543% | 0.540% | 4.515% | 4.515% |
| statemate | 4,722,031 → 4,692,103 | 1.494207 → 1.484737 | 376,291 → 376,291 | 66,603 → 56,627 | 21.075398 → 17.918661 | 0.638% | 0.634% | 14.978% | 14.978% |

### A → C: Speculative history with live training

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,905,364 → 5,849,124 | 1.325899 → 1.313271 | 512,593 → 512,593 | 139,739 → 119,890 | 31.374822 → 26.918236 | 0.962% | 0.952% | 14.204% | 14.204% |
| bench_branch_heavy | 14,515 → 14,375 | 2.042640 → 2.022938 | 2,013 → 2,013 | 577 → 540 | 81.198987 → 75.992119 | 0.974% | 0.965% | 6.412% | 6.412% |
| coremark | 5,856,929 → 5,807,962 | 2.024416 → 2.007491 | 719,810 → 719,810 | 147,760 → 135,652 | 51.072449 → 46.887384 | 0.843% | 0.836% | 8.194% | 8.194% |
| crc32 | 6,102,235 → 6,102,235 | 1.522268 → 1.522268 | 174,591 → 174,591 | 344 → 344 | 0.085814 → 0.085814 | 0.000% | 0.000% | 0.000% | 0.000% |
| edn | 5,300,503 → 5,300,746 | 1.783164 → 1.783246 | 338,986 → 338,986 | 10,452 → 10,533 | 3.516200 → 3.543450 | -0.005% | -0.005% | -0.775% | -0.775% |
| huffbench | 4,451,076 → 4,146,536 | 2.120820 → 1.975715 | 638,859 → 638,859 | 191,090 → 115,604 | 91.049347 → 55.082258 | 7.344% | 6.842% | 39.503% | 39.503% |
| matmult-int | 5,423,045 → 5,423,273 | 1.753571 → 1.753644 | 453,376 → 453,376 | 16,653 → 16,729 | 5.384837 → 5.409412 | -0.004% | -0.004% | -0.456% | -0.456% |
| nettle-aes | 5,329,453 → 5,330,824 | 1.253679 → 1.254001 | 69,541 → 69,541 | 9,123 → 9,732 | 2.146057 → 2.289316 | -0.026% | -0.026% | -6.675% | -6.675% |
| sglib-combined | 5,009,925 → 4,950,401 | 2.060027 → 2.035552 | 607,229 → 607,229 | 175,043 → 159,612 | 71.975806 → 65.630744 | 1.202% | 1.188% | 8.816% | 8.816% |
| statemate | 4,742,011 → 4,751,992 | 1.500530 → 1.503688 | 376,291 → 376,291 | 73,263 → 76,590 | 23.182843 → 24.235616 | -0.210% | -0.210% | -4.541% | -4.541% |

### C → D: Checkpointed training with speculative history

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,849,124 → 5,832,611 | 1.313271 → 1.309564 | 512,593 → 512,593 | 119,890 → 115,644 | 26.918236 → 25.964905 | 0.283% | 0.282% | 3.542% | 3.542% |
| bench_branch_heavy | 14,375 → 14,352 | 2.022938 → 2.019702 | 2,013 → 2,013 | 540 → 512 | 75.992119 → 72.051787 | 0.160% | 0.160% | 5.185% | 5.185% |
| coremark | 5,807,962 → 5,696,997 | 2.007491 → 1.969136 | 719,810 → 719,810 | 135,652 → 101,418 | 46.887384 → 35.054586 | 1.948% | 1.911% | 25.237% | 25.237% |
| crc32 | 6,102,235 → 6,102,737 | 1.522268 → 1.522393 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.008% | -0.008% | -48.547% | -48.547% |
| edn | 5,300,746 → 5,300,503 | 1.783246 → 1.783164 | 338,986 → 338,986 | 10,533 → 10,452 | 3.543450 → 3.516200 | 0.005% | 0.005% | 0.769% | 0.769% |
| huffbench | 4,146,536 → 4,124,149 | 1.975715 → 1.965048 | 638,859 → 638,859 | 115,604 → 109,903 | 55.082258 → 52.365882 | 0.543% | 0.540% | 4.931% | 4.931% |
| matmult-int | 5,423,273 → 5,422,792 | 1.753644 → 1.753489 | 453,376 → 453,376 | 16,729 → 16,581 | 5.409412 → 5.361555 | 0.009% | 0.009% | 0.885% | 0.885% |
| nettle-aes | 5,330,824 → 5,323,855 | 1.254001 → 1.252362 | 69,541 → 69,541 | 9,732 → 7,233 | 2.289316 → 1.701461 | 0.131% | 0.131% | 25.678% | 25.678% |
| sglib-combined | 4,950,401 → 4,873,739 | 2.035552 → 2.004029 | 607,229 → 607,229 | 159,612 → 136,959 | 65.630744 → 56.316073 | 1.573% | 1.549% | 14.193% | 14.193% |
| statemate | 4,751,992 → 4,692,103 | 1.503688 → 1.484737 | 376,291 → 376,291 | 76,590 → 56,627 | 24.235616 → 17.918661 | 1.276% | 1.260% | 26.065% | 26.065% |

### A → D: Combined current-SGF result

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,905,364 → 5,832,611 | 1.325899 → 1.309564 | 512,593 → 512,593 | 139,739 → 115,644 | 31.374822 → 25.964905 | 1.247% | 1.232% | 17.243% | 17.243% |
| bench_branch_heavy | 14,515 → 14,352 | 2.042640 → 2.019702 | 2,013 → 2,013 | 577 → 512 | 81.198987 → 72.051787 | 1.136% | 1.123% | 11.265% | 11.265% |
| coremark | 5,856,929 → 5,696,997 | 2.024416 → 1.969136 | 719,810 → 719,810 | 147,760 → 101,418 | 51.072449 → 35.054586 | 2.807% | 2.731% | 31.363% | 31.363% |
| crc32 | 6,102,235 → 6,102,737 | 1.522268 → 1.522393 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.008% | -0.008% | -48.547% | -48.547% |
| edn | 5,300,503 → 5,300,503 | 1.783164 → 1.783164 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 4,451,076 → 4,124,149 | 2.120820 → 1.965048 | 638,859 → 638,859 | 191,090 → 109,903 | 91.049347 → 52.365882 | 7.927% | 7.345% | 42.486% | 42.486% |
| matmult-int | 5,423,045 → 5,422,792 | 1.753571 → 1.753489 | 453,376 → 453,376 | 16,653 → 16,581 | 5.384837 → 5.361555 | 0.005% | 0.005% | 0.432% | 0.432% |
| nettle-aes | 5,329,453 → 5,323,855 | 1.253679 → 1.252362 | 69,541 → 69,541 | 9,123 → 7,233 | 2.146057 → 1.701461 | 0.105% | 0.105% | 20.717% | 20.717% |
| sglib-combined | 5,009,925 → 4,873,739 | 2.060027 → 2.004029 | 607,229 → 607,229 | 175,043 → 136,959 | 71.975806 → 56.316073 | 2.794% | 2.718% | 21.757% | 21.757% |
| statemate | 4,742,011 → 4,692,103 | 1.500530 → 1.484737 | 376,291 → 376,291 | 73,263 → 56,627 | 23.182843 → 17.918661 | 1.064% | 1.052% | 22.707% | 22.707% |

### Full-suite geometric-mean comparisons

| Comparison | Geomean speedup | Mean CPI reduction | Mean miss reduction | Mean MPKI reduction | Workload W/T/L |
|---|---:|---:|---:|---:|---:|
| A → B | 1.014481× (1.448%) | 1.401% | 8.955% | 8.955% | 8/1/1 |
| B → D | 1.002308× (0.231%) | 0.230% | 3.294% | 3.294% | 5/2/3 |
| A → C | 1.010862× (1.086%) | 1.054% | 6.468% | 6.468% | 5/1/4 |
| C → D | 1.005896× (0.590%) | 0.584% | 5.794% | 5.794% | 9/0/1 |
| A → D | 1.016822× (1.682%) | 1.630% | 11.942% | 11.942% | 8/1/1 |

### Workload-level factorial effects

| Workload | Speculative main effect | Checkpointed-training main effect | Interaction |
|---|---:|---:|---:|
| aha-mont64 | +0.005391 log (0.541%) | +0.007006 log (0.703%) | -0.008357 log (-0.832%) |
| bench_branch_heavy | +0.008076 log (0.811%) | +0.003218 log (0.322%) | -0.003233 log (-0.323%) |
| coremark | +0.007757 log (0.779%) | +0.019929 log (2.013%) | -0.001277 log (-0.128%) |
| crc32 | +0.000000 log (0.000%) | -0.000082 log (-0.008%) | +0.000000 log (0.000%) |
| edn | -0.000023 log (-0.002%) | +0.000023 log (0.002%) | +0.000046 log (0.005%) |
| huffbench | +0.033717 log (3.429%) | +0.042569 log (4.349%) | -0.074310 log (-7.162%) |
| matmult-int | -0.000021 log (-0.002%) | +0.000068 log (0.007%) | +0.000041 log (0.004%) |
| nettle-aes | -0.000166 log (-0.017%) | +0.001217 log (0.122%) | +0.000182 log (0.018%) |
| sglib-combined | +0.008684 log (0.872%) | +0.018876 log (1.905%) | -0.006537 log (-0.652%) |
| statemate | +0.002128 log (0.213%) | +0.008453 log (0.849%) | +0.008461 log (0.850%) |

### Balanced factorial interpretation

| Effect | Log-speedup | Equivalent speedup |
|---|---:|---:|
| Speculative-history prediction main effect | +0.006554 | 1.006576× (0.658%) |
| Checkpointed-training main effect | +0.010128 | 1.010179× (1.018%) |
| Interaction | -0.008498 | 0.991538× (-0.846%) |

The checked identities are `exp(E_S)=sqrt(G(A→C)·G(B→D))`, `exp(E_T)=sqrt(G(A→B)·G(C→D))`, `exp(E_I)=G(B→D)/G(A→C)=G(C→D)/G(A→B)`, and `ln G(A→D)=E_S+E_T`.  All numerical residuals were at most 1e-12.

At 7 stages, the balanced speculative-history main effect is +0.658% and the balanced checkpointed-training main effect is +1.018%.  Checkpointed training has the larger absolute balanced effect.  The interaction is -0.846%, which is the change in one factor's conditional speedup when the other factor is enabled; it is reported separately and is not an additional diagonal term in A→D.

## 8-stage results

### Raw per-workload metrics

| Workload | A: legacy baseline | B: checkpoint-corrected baseline | C: speculative history + live training | D: current SGF | Result word |
|---|---|---|---|---|---|
| aha-mont64 | 5,917,639 cyc; 4,453,858 inst; 512,593 br; 139,739 miss; CPI 1.328655; MPKI 31.374822 | 5,851,959 cyc; 4,453,858 inst; 512,593 br; 118,002 miss; CPI 1.313908; MPKI 26.494334 | 5,861,387 cyc; 4,453,858 inst; 512,593 br; 119,886 miss; CPI 1.316025; MPKI 26.917338 | 5,844,414 cyc; 4,453,858 inst; 512,593 br; 115,644 miss; CPI 1.312214; MPKI 25.964905 | `0x00000001` |
| bench_branch_heavy | 15,173 cyc; 7,106 inst; 2,013 br; 577 miss; CPI 2.135238; MPKI 81.198987 | 15,103 cyc; 7,106 inst; 2,013 br; 549 miss; CPI 2.125387; MPKI 77.258655 | 15,084 cyc; 7,106 inst; 2,013 br; 544 miss; CPI 2.122713; MPKI 76.555024 | 14,953 cyc; 7,106 inst; 2,013 br; 502 miss; CPI 2.104278; MPKI 70.644526 | `0x00000361` |
| coremark | 6,323,069 cyc; 2,893,145 inst; 719,810 br; 147,760 miss; CPI 2.185535; MPKI 51.072449 | 6,203,837 cyc; 2,893,145 inst; 719,810 br; 112,799 miss; CPI 2.144323; MPKI 38.988367 | 6,269,222 cyc; 2,893,145 inst; 719,810 br; 134,824 miss; CPI 2.166923; MPKI 46.601190 | 6,165,355 cyc; 2,893,145 inst; 719,810 br; 102,053 miss; CPI 2.131022; MPKI 35.274070 | `0x0000000a` |
| crc32 | 6,276,316 cyc; 4,008,648 inst; 174,591 br; 344 miss; CPI 1.565694; MPKI 0.085814 | 6,276,818 cyc; 4,008,648 inst; 174,591 br; 511 miss; CPI 1.565819; MPKI 0.127474 | 6,276,313 cyc; 4,008,648 inst; 174,591 br; 343 miss; CPI 1.565693; MPKI 0.085565 | 6,276,824 cyc; 4,008,648 inst; 174,591 br; 513 miss; CPI 1.565821; MPKI 0.127973 | `0x00000001` |
| edn | 5,823,604 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.959143; MPKI 3.516200 | 5,823,604 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.959143; MPKI 3.516200 | 5,823,847 cyc; 2,972,527 inst; 338,986 br; 10,533 miss; CPI 1.959224; MPKI 3.543450 | 5,823,604 cyc; 2,972,527 inst; 338,986 br; 10,452 miss; CPI 1.959143; MPKI 3.516200 | `0x00000001` |
| huffbench | 4,867,504 cyc; 2,098,752 inst; 638,859 br; 191,090 miss; CPI 2.319237; MPKI 91.049347 | 4,526,423 cyc; 2,098,752 inst; 638,859 br; 105,487 miss; CPI 2.156721; MPKI 50.261775 | 4,569,589 cyc; 2,098,752 inst; 638,859 br; 117,773 miss; CPI 2.177289; MPKI 56.115730 | 4,542,206 cyc; 2,098,752 inst; 638,859 br; 110,192 miss; CPI 2.164241; MPKI 52.503583 | `0x00000000` |
| matmult-int | 6,171,847 cyc; 3,092,573 inst; 453,376 br; 16,653 miss; CPI 1.995700; MPKI 5.384837 | 6,171,591 cyc; 3,092,573 inst; 453,376 br; 16,580 miss; CPI 1.995617; MPKI 5.361232 | 6,172,075 cyc; 3,092,573 inst; 453,376 br; 16,729 miss; CPI 1.995773; MPKI 5.409412 | 6,171,594 cyc; 3,092,573 inst; 453,376 br; 16,581 miss; CPI 1.995618; MPKI 5.361555 | `0x00000000` |
| nettle-aes | 5,976,595 cyc; 4,251,052 inst; 69,541 br; 9,123 miss; CPI 1.405910; MPKI 2.146057 | 5,970,594 cyc; 4,251,052 inst; 69,541 br; 7,148 miss; CPI 1.404498; MPKI 1.681466 | 5,983,201 cyc; 4,251,052 inst; 69,541 br; 11,477 miss; CPI 1.407464; MPKI 2.699802 | 5,970,984 cyc; 4,251,052 inst; 69,541 br; 7,229 miss; CPI 1.404590; MPKI 1.700520 | `0x00000000` |
| sglib-combined | 5,463,984 cyc; 2,431,970 inst; 607,229 br; 175,043 miss; CPI 2.246732; MPKI 71.975806 | 5,354,605 cyc; 2,431,970 inst; 607,229 br; 143,435 miss; CPI 2.201756; MPKI 58.978935 | 5,409,938 cyc; 2,431,970 inst; 607,229 br; 161,291 miss; CPI 2.224509; MPKI 66.321131 | 5,353,364 cyc; 2,431,970 inst; 607,229 br; 144,334 miss; CPI 2.201246; MPKI 59.348594 | `0x00000000` |
| statemate | 5,371,382 cyc; 3,160,225 inst; 376,291 br; 73,263 miss; CPI 1.699683; MPKI 23.182843 | 5,351,402 cyc; 3,160,225 inst; 376,291 br; 66,603 miss; CPI 1.693361; MPKI 21.075398 | 5,381,363 cyc; 3,160,225 inst; 376,291 br; 76,590 miss; CPI 1.702842; MPKI 24.235616 | 5,321,474 cyc; 3,160,225 inst; 376,291 br; 56,627 miss; CPI 1.683891; MPKI 17.918661 | `0x00000000` |

### A → B: Checkpointed training alone

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,917,639 → 5,851,959 | 1.328655 → 1.313908 | 512,593 → 512,593 | 139,739 → 118,002 | 31.374822 → 26.494334 | 1.122% | 1.110% | 15.555% | 15.555% |
| bench_branch_heavy | 15,173 → 15,103 | 2.135238 → 2.125387 | 2,013 → 2,013 | 577 → 549 | 81.198987 → 77.258655 | 0.463% | 0.461% | 4.853% | 4.853% |
| coremark | 6,323,069 → 6,203,837 | 2.185535 → 2.144323 | 719,810 → 719,810 | 147,760 → 112,799 | 51.072449 → 38.988367 | 1.922% | 1.886% | 23.661% | 23.661% |
| crc32 | 6,276,316 → 6,276,818 | 1.565694 → 1.565819 | 174,591 → 174,591 | 344 → 511 | 0.085814 → 0.127474 | -0.008% | -0.008% | -48.547% | -48.547% |
| edn | 5,823,604 → 5,823,604 | 1.959143 → 1.959143 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 4,867,504 → 4,526,423 | 2.319237 → 2.156721 | 638,859 → 638,859 | 191,090 → 105,487 | 91.049347 → 50.261775 | 7.535% | 7.007% | 44.797% | 44.797% |
| matmult-int | 6,171,847 → 6,171,591 | 1.995700 → 1.995617 | 453,376 → 453,376 | 16,653 → 16,580 | 5.384837 → 5.361232 | 0.004% | 0.004% | 0.438% | 0.438% |
| nettle-aes | 5,976,595 → 5,970,594 | 1.405910 → 1.404498 | 69,541 → 69,541 | 9,123 → 7,148 | 2.146057 → 1.681466 | 0.101% | 0.100% | 21.649% | 21.649% |
| sglib-combined | 5,463,984 → 5,354,605 | 2.246732 → 2.201756 | 607,229 → 607,229 | 175,043 → 143,435 | 71.975806 → 58.978935 | 2.043% | 2.002% | 18.057% | 18.057% |
| statemate | 5,371,382 → 5,351,402 | 1.699683 → 1.693361 | 376,291 → 376,291 | 73,263 → 66,603 | 23.182843 → 21.075398 | 0.373% | 0.372% | 9.091% | 9.091% |

### B → D: Speculative-history freshness with checkpointed training

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,851,959 → 5,844,414 | 1.313908 → 1.312214 | 512,593 → 512,593 | 118,002 → 115,644 | 26.494334 → 25.964905 | 0.129% | 0.129% | 1.998% | 1.998% |
| bench_branch_heavy | 15,103 → 14,953 | 2.125387 → 2.104278 | 2,013 → 2,013 | 549 → 502 | 77.258655 → 70.644526 | 1.003% | 0.993% | 8.561% | 8.561% |
| coremark | 6,203,837 → 6,165,355 | 2.144323 → 2.131022 | 719,810 → 719,810 | 112,799 → 102,053 | 38.988367 → 35.274070 | 0.624% | 0.620% | 9.527% | 9.527% |
| crc32 | 6,276,818 → 6,276,824 | 1.565819 → 1.565821 | 174,591 → 174,591 | 511 → 513 | 0.127474 → 0.127973 | -0.000% | -0.000% | -0.391% | -0.391% |
| edn | 5,823,604 → 5,823,604 | 1.959143 → 1.959143 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 4,526,423 → 4,542,206 | 2.156721 → 2.164241 | 638,859 → 638,859 | 105,487 → 110,192 | 50.261775 → 52.503583 | -0.347% | -0.349% | -4.460% | -4.460% |
| matmult-int | 6,171,591 → 6,171,594 | 1.995617 → 1.995618 | 453,376 → 453,376 | 16,580 → 16,581 | 5.361232 → 5.361555 | -0.000% | -0.000% | -0.006% | -0.006% |
| nettle-aes | 5,970,594 → 5,970,984 | 1.404498 → 1.404590 | 69,541 → 69,541 | 7,148 → 7,229 | 1.681466 → 1.700520 | -0.007% | -0.007% | -1.133% | -1.133% |
| sglib-combined | 5,354,605 → 5,353,364 | 2.201756 → 2.201246 | 607,229 → 607,229 | 143,435 → 144,334 | 58.978935 → 59.348594 | 0.023% | 0.023% | -0.627% | -0.627% |
| statemate | 5,351,402 → 5,321,474 | 1.693361 → 1.683891 | 376,291 → 376,291 | 66,603 → 56,627 | 21.075398 → 17.918661 | 0.562% | 0.559% | 14.978% | 14.978% |

### A → C: Speculative history with live training

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,917,639 → 5,861,387 | 1.328655 → 1.316025 | 512,593 → 512,593 | 139,739 → 119,886 | 31.374822 → 26.917338 | 0.960% | 0.951% | 14.207% | 14.207% |
| bench_branch_heavy | 15,173 → 15,084 | 2.135238 → 2.122713 | 2,013 → 2,013 | 577 → 544 | 81.198987 → 76.555024 | 0.590% | 0.587% | 5.719% | 5.719% |
| coremark | 6,323,069 → 6,269,222 | 2.185535 → 2.166923 | 719,810 → 719,810 | 147,760 → 134,824 | 51.072449 → 46.601190 | 0.859% | 0.852% | 8.755% | 8.755% |
| crc32 | 6,276,316 → 6,276,313 | 1.565694 → 1.565693 | 174,591 → 174,591 | 344 → 343 | 0.085814 → 0.085565 | 0.000% | 0.000% | 0.291% | 0.291% |
| edn | 5,823,604 → 5,823,847 | 1.959143 → 1.959224 | 338,986 → 338,986 | 10,452 → 10,533 | 3.516200 → 3.543450 | -0.004% | -0.004% | -0.775% | -0.775% |
| huffbench | 4,867,504 → 4,569,589 | 2.319237 → 2.177289 | 638,859 → 638,859 | 191,090 → 117,773 | 91.049347 → 56.115730 | 6.520% | 6.120% | 38.368% | 38.368% |
| matmult-int | 6,171,847 → 6,172,075 | 1.995700 → 1.995773 | 453,376 → 453,376 | 16,653 → 16,729 | 5.384837 → 5.409412 | -0.004% | -0.004% | -0.456% | -0.456% |
| nettle-aes | 5,976,595 → 5,983,201 | 1.405910 → 1.407464 | 69,541 → 69,541 | 9,123 → 11,477 | 2.146057 → 2.699802 | -0.110% | -0.111% | -25.803% | -25.803% |
| sglib-combined | 5,463,984 → 5,409,938 | 2.246732 → 2.224509 | 607,229 → 607,229 | 175,043 → 161,291 | 71.975806 → 66.321131 | 0.999% | 0.989% | 7.856% | 7.856% |
| statemate | 5,371,382 → 5,381,363 | 1.699683 → 1.702842 | 376,291 → 376,291 | 73,263 → 76,590 | 23.182843 → 24.235616 | -0.185% | -0.186% | -4.541% | -4.541% |

### C → D: Checkpointed training with speculative history

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,861,387 → 5,844,414 | 1.316025 → 1.312214 | 512,593 → 512,593 | 119,886 → 115,644 | 26.917338 → 25.964905 | 0.290% | 0.290% | 3.538% | 3.538% |
| bench_branch_heavy | 15,084 → 14,953 | 2.122713 → 2.104278 | 2,013 → 2,013 | 544 → 502 | 76.555024 → 70.644526 | 0.876% | 0.868% | 7.721% | 7.721% |
| coremark | 6,269,222 → 6,165,355 | 2.166923 → 2.131022 | 719,810 → 719,810 | 134,824 → 102,053 | 46.601190 → 35.274070 | 1.685% | 1.657% | 24.307% | 24.307% |
| crc32 | 6,276,313 → 6,276,824 | 1.565693 → 1.565821 | 174,591 → 174,591 | 343 → 513 | 0.085565 → 0.127973 | -0.008% | -0.008% | -49.563% | -49.563% |
| edn | 5,823,847 → 5,823,604 | 1.959224 → 1.959143 | 338,986 → 338,986 | 10,533 → 10,452 | 3.543450 → 3.516200 | 0.004% | 0.004% | 0.769% | 0.769% |
| huffbench | 4,569,589 → 4,542,206 | 2.177289 → 2.164241 | 638,859 → 638,859 | 117,773 → 110,192 | 56.115730 → 52.503583 | 0.603% | 0.599% | 6.437% | 6.437% |
| matmult-int | 6,172,075 → 6,171,594 | 1.995773 → 1.995618 | 453,376 → 453,376 | 16,729 → 16,581 | 5.409412 → 5.361555 | 0.008% | 0.008% | 0.885% | 0.885% |
| nettle-aes | 5,983,201 → 5,970,984 | 1.407464 → 1.404590 | 69,541 → 69,541 | 11,477 → 7,229 | 2.699802 → 1.700520 | 0.205% | 0.204% | 37.013% | 37.013% |
| sglib-combined | 5,409,938 → 5,353,364 | 2.224509 → 2.201246 | 607,229 → 607,229 | 161,291 → 144,334 | 66.321131 → 59.348594 | 1.057% | 1.046% | 10.513% | 10.513% |
| statemate | 5,381,363 → 5,321,474 | 1.702842 → 1.683891 | 376,291 → 376,291 | 76,590 → 56,627 | 24.235616 → 17.918661 | 1.125% | 1.113% | 26.065% | 26.065% |

### A → D: Combined current-SGF result

| Workload | Cycles L→R | CPI L→R | Cond. branches L→R | Misses L→R | MPKI L→R | Speedup | CPI reduction | Miss reduction | MPKI reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| aha-mont64 | 5,917,639 → 5,844,414 | 1.328655 → 1.312214 | 512,593 → 512,593 | 139,739 → 115,644 | 31.374822 → 25.964905 | 1.253% | 1.237% | 17.243% | 17.243% |
| bench_branch_heavy | 15,173 → 14,953 | 2.135238 → 2.104278 | 2,013 → 2,013 | 577 → 502 | 81.198987 → 70.644526 | 1.471% | 1.450% | 12.998% | 12.998% |
| coremark | 6,323,069 → 6,165,355 | 2.185535 → 2.131022 | 719,810 → 719,810 | 147,760 → 102,053 | 51.072449 → 35.274070 | 2.558% | 2.494% | 30.933% | 30.933% |
| crc32 | 6,276,316 → 6,276,824 | 1.565694 → 1.565821 | 174,591 → 174,591 | 344 → 513 | 0.085814 → 0.127973 | -0.008% | -0.008% | -49.128% | -49.128% |
| edn | 5,823,604 → 5,823,604 | 1.959143 → 1.959143 | 338,986 → 338,986 | 10,452 → 10,452 | 3.516200 → 3.516200 | 0.000% | 0.000% | 0.000% | 0.000% |
| huffbench | 4,867,504 → 4,542,206 | 2.319237 → 2.164241 | 638,859 → 638,859 | 191,090 → 110,192 | 91.049347 → 52.503583 | 7.162% | 6.683% | 42.335% | 42.335% |
| matmult-int | 6,171,847 → 6,171,594 | 1.995700 → 1.995618 | 453,376 → 453,376 | 16,653 → 16,581 | 5.384837 → 5.361555 | 0.004% | 0.004% | 0.432% | 0.432% |
| nettle-aes | 5,976,595 → 5,970,984 | 1.405910 → 1.404590 | 69,541 → 69,541 | 9,123 → 7,229 | 2.146057 → 1.700520 | 0.094% | 0.094% | 20.761% | 20.761% |
| sglib-combined | 5,463,984 → 5,353,364 | 2.246732 → 2.201246 | 607,229 → 607,229 | 175,043 → 144,334 | 71.975806 → 59.348594 | 2.066% | 2.025% | 17.544% | 17.544% |
| statemate | 5,371,382 → 5,321,474 | 1.699683 → 1.683891 | 376,291 → 376,291 | 73,263 → 56,627 | 23.182843 → 17.918661 | 0.938% | 0.929% | 22.707% | 22.707% |

### Full-suite geometric-mean comparisons

| Comparison | Geomean speedup | Mean CPI reduction | Mean miss reduction | Mean MPKI reduction | Workload W/T/L |
|---|---:|---:|---:|---:|---:|
| A → B | 1.013327× (1.333%) | 1.293% | 8.955% | 8.955% | 8/1/1 |
| B → D | 1.001981× (0.198%) | 0.197% | 2.845% | 2.845% | 5/1/4 |
| A → C | 1.009449× (0.945%) | 0.919% | 4.362% | 4.362% | 6/0/4 |
| C → D | 1.005829× (0.583%) | 0.578% | 6.768% | 6.768% | 9/0/1 |
| A → D | 1.015334× (1.533%) | 1.491% | 11.583% | 11.583% | 8/1/1 |

### Workload-level factorial effects

| Workload | Speculative main effect | Checkpointed-training main effect | Interaction |
|---|---:|---:|---:|
| aha-mont64 | +0.005421 log (0.544%) | +0.007031 log (0.706%) | -0.008261 log (-0.823%) |
| bench_branch_heavy | +0.007932 log (0.796%) | +0.006673 log (0.670%) | +0.004098 log (0.411%) |
| coremark | +0.007387 log (0.741%) | +0.017872 log (1.803%) | -0.002330 log (-0.233%) |
| crc32 | -0.000000 log (-0.000%) | -0.000081 log (-0.008%) | -0.000001 log (-0.000%) |
| edn | -0.000021 log (-0.002%) | +0.000021 log (0.002%) | +0.000042 log (0.004%) |
| huffbench | +0.029839 log (3.029%) | +0.039330 log (4.011%) | -0.066639 log (-6.447%) |
| matmult-int | -0.000019 log (-0.002%) | +0.000060 log (0.006%) | +0.000036 log (0.004%) |
| nettle-aes | -0.000585 log (-0.058%) | +0.001524 log (0.153%) | +0.001039 log (0.104%) |
| sglib-combined | +0.005086 log (0.510%) | +0.015367 log (1.549%) | -0.009709 log (-0.966%) |
| statemate | +0.001876 log (0.188%) | +0.007459 log (0.749%) | +0.007465 log (0.749%) |

### Balanced factorial interpretation

| Effect | Log-speedup | Equivalent speedup |
|---|---:|---:|
| Speculative-history prediction main effect | +0.005692 | 1.005708× (0.571%) |
| Checkpointed-training main effect | +0.009526 | 1.009571× (0.957%) |
| Interaction | -0.007426 | 0.992602× (-0.740%) |

The checked identities are `exp(E_S)=sqrt(G(A→C)·G(B→D))`, `exp(E_T)=sqrt(G(A→B)·G(C→D))`, `exp(E_I)=G(B→D)/G(A→C)=G(C→D)/G(A→B)`, and `ln G(A→D)=E_S+E_T`.  All numerical residuals were at most 1e-12.

At 8 stages, the balanced speculative-history main effect is +0.571% and the balanced checkpointed-training main effect is +0.957%.  Checkpointed training has the larger absolute balanced effect.  The interaction is -0.740%, which is the change in one factor's conditional speedup when the other factor is enabled; it is reported separately and is not an additional diagonal term in A→D.

## Workload speedup regressions

| Stage | Comparison | Workload | Cycles L→R | Speedup | Speedup percent | Miss reduction | MPKI reduction |
|---:|---|---|---:|---:|---:|---:|---:|
| 6 | B → D | bench_branch_heavy | 13,049 → 13,088 | 0.997020171× | -0.297983% | -2.457% | -2.457% |
| 6 | A → B | crc32 | 5,578,969 → 5,579,470 | 0.999910207× | -0.008979% | -48.547% | -48.547% |
| 6 | C → D | crc32 | 5,578,969 → 5,579,470 | 0.999910207× | -0.008979% | -48.547% | -48.547% |
| 6 | A → D | crc32 | 5,578,969 → 5,579,470 | 0.999910207× | -0.008979% | -48.547% | -48.547% |
| 7 | A → B | crc32 | 6,102,235 → 6,102,737 | 0.999917742× | -0.008226% | -48.547% | -48.547% |
| 7 | C → D | crc32 | 6,102,235 → 6,102,737 | 0.999917742× | -0.008226% | -48.547% | -48.547% |
| 7 | A → D | crc32 | 6,102,235 → 6,102,737 | 0.999917742× | -0.008226% | -48.547% | -48.547% |
| 8 | A → B | crc32 | 6,276,316 → 6,276,818 | 0.999920023× | -0.007998% | -48.547% | -48.547% |
| 8 | B → D | crc32 | 6,276,818 → 6,276,824 | 0.999999044× | -0.000096% | -0.391% | -0.391% |
| 8 | C → D | crc32 | 6,276,313 → 6,276,824 | 0.999918589× | -0.008141% | -49.563% | -49.563% |
| 8 | A → D | crc32 | 6,276,316 → 6,276,824 | 0.999919067× | -0.008093% | -49.128% | -49.128% |
| 6 | A → C | edn | 4,961,349 → 4,961,592 | 0.999951024× | -0.004898% | -0.775% | -0.775% |
| 7 | A → C | edn | 5,300,503 → 5,300,746 | 0.999954157× | -0.004584% | -0.775% | -0.775% |
| 8 | A → C | edn | 5,823,604 → 5,823,847 | 0.999958275× | -0.004172% | -0.775% | -0.775% |
| 6 | B → D | huffbench | 3,655,698 → 3,668,682 | 0.996460854× | -0.353915% | -4.099% | -4.099% |
| 7 | B → D | huffbench | 4,109,995 → 4,124,149 | 0.996568019× | -0.343198% | -4.186% | -4.186% |
| 8 | B → D | huffbench | 4,526,423 → 4,542,206 | 0.996525257× | -0.347474% | -4.460% | -4.460% |
| 6 | B → D | matmult-int | 4,969,327 → 4,969,330 | 0.999999396× | -0.000060% | -0.006% | -0.006% |
| 6 | A → C | matmult-int | 4,969,546 → 4,969,774 | 0.999954123× | -0.004588% | -0.456% | -0.456% |
| 7 | B → D | matmult-int | 5,422,789 → 5,422,792 | 0.999999447× | -0.000055% | -0.006% | -0.006% |
| 7 | A → C | matmult-int | 5,423,045 → 5,423,273 | 0.999957959× | -0.004204% | -0.456% | -0.456% |
| 8 | B → D | matmult-int | 6,171,591 → 6,171,594 | 0.999999514× | -0.000049% | -0.006% | -0.006% |
| 8 | A → C | matmult-int | 6,171,847 → 6,172,075 | 0.999963059× | -0.003694% | -0.456% | -0.456% |
| 6 | A → C | nettle-aes | 5,267,277 → 5,274,291 | 0.998670153× | -0.132985% | -25.628% | -25.628% |
| 7 | B → D | nettle-aes | 5,323,452 → 5,323,855 | 0.999924303× | -0.007570% | -1.189% | -1.189% |
| 7 | A → C | nettle-aes | 5,329,453 → 5,330,824 | 0.999742816× | -0.025718% | -6.675% | -6.675% |
| 8 | B → D | nettle-aes | 5,970,594 → 5,970,984 | 0.999934684× | -0.006532% | -1.133% | -1.133% |
| 8 | A → C | nettle-aes | 5,976,595 → 5,983,201 | 0.998895909× | -0.110409% | -25.803% | -25.803% |
| 6 | A → C | statemate | 4,335,743 → 4,355,714 | 0.995414988× | -0.458501% | -9.519% | -9.519% |
| 7 | A → C | statemate | 4,742,011 → 4,751,992 | 0.997899618× | -0.210038% | -4.541% | -4.541% |
| 8 | A → C | statemate | 5,371,382 → 5,381,363 | 0.998145265× | -0.185473% | -4.541% | -4.541% |

## Direct research answers

The conditional comparisons answer the isolation questions directly: A→B is checkpointed training alone with resolved prediction; B→D is speculative-history freshness with training matched; A→C is speculative history under live training; C→D is checkpointed training with speculative history already present; A→D is the current combined result.

- **6 stages:** The original combined A→D result is 1.757%.  Speculative history is 0.127% when checkpointed training is held fixed (B→D), versus 1.230% with live training (A→C); its balanced main effect is 0.677%.  Checkpointed training is 0.520% with speculative history held fixed (C→D), versus 1.628% with resolved prediction (A→B); its balanced main effect is 1.072%. The interaction is -1.090%; it quantifies the difference between those conditional effects rather than a separate additive share of A→D.  On the balanced log-speedup scale, the two main effects account for 38.7% (prediction history) and 61.3% (training checkpoint) of `ln G(A→D)`.

- **7 stages:** The original combined A→D result is 1.682%.  Speculative history is 0.231% when checkpointed training is held fixed (B→D), versus 1.086% with live training (A→C); its balanced main effect is 0.658%.  Checkpointed training is 0.590% with speculative history held fixed (C→D), versus 1.448% with resolved prediction (A→B); its balanced main effect is 1.018%. The interaction is -0.846%; it quantifies the difference between those conditional effects rather than a separate additive share of A→D.  On the balanced log-speedup scale, the two main effects account for 39.3% (prediction history) and 60.7% (training checkpoint) of `ln G(A→D)`.

- **8 stages:** The original combined A→D result is 1.533%.  Speculative history is 0.198% when checkpointed training is held fixed (B→D), versus 0.945% with live training (A→C); its balanced main effect is 0.571%.  Checkpointed training is 0.583% with speculative history held fixed (C→D), versus 1.333% with resolved prediction (A→B); its balanced main effect is 0.957%. The interaction is -0.740%; it quantifies the difference between those conditional effects rather than a separate additive share of A→D.  On the balanced log-speedup scale, the two main effects account for 37.4% (prediction history) and 62.6% (training checkpoint) of `ln G(A→D)`.

