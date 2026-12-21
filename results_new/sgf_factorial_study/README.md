# Custom-core SGF factorial study

This directory contains the simulation-only infrastructure for the fixed 2×2
ablation. It does not replace or edit the canonical predictors or pipeline
tops.

The cells are:

- A: canonical legacy baseline.
- B: resolved-history prediction with prediction-time checkpoint training.
- C: speculative-history prediction with live resolution-time training.
- D: canonical current SGF with `CONF_FILTER=0`.

Run the full Icarus primary matrix:

```sh
python3 results_new/sgf_factorial_study/run_factorial.py \
  --backend icarus --jobs 4
```

Run the fixed practical Verilator cross-check:

```sh
python3 results_new/sgf_factorial_study/run_factorial.py \
  --backend verilator --jobs 4 \
  --benchmarks bench_branch_heavy coremark huffbench crc32
```

Regenerate the analysis after both runs:

```sh
python3 results_new/sgf_factorial_study/analyze_factorial.py
```

The runner deliberately does not reuse unkeyed simulation logs. The primary
measurements are in `results_new/sgf_factorial_ablation.csv`; raw logs,
comparisons, factorial effects, source/image hashes, and paired simulator
checks are in `results_new/sgf_factorial_artifacts/`.
