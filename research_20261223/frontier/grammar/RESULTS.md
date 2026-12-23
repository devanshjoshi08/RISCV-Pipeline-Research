# Scheduling grammar-conditioned output projections

Status — demoted. Simple online grouping explains essentially all estimated gain at fixed residency. The underlying grammar masks are measured on teacher-forced traces, whereas memory traffic is a lower model. See [locked screen](PLAN.md).

Run from this folder on the existing cached tokenizer checkpoint.

```
sh py.sh masks.py 96 qwen smol
sh py.sh coverage.py qwen smol > coverage.csv
sh py.sh simulate.py qwen smol > panel.csv
python3 -B summary.py panel.csv > summary.csv
sh py.sh forced.py qwen smol > forced.csv
sh py.sh wider.py qwen smol > wider.csv
```

325 and 324 accepted documents yield 38,874 and 44,584 projection masks for Qwen and SmolLM respectively. No admitted trajectory violates the computed next-token masks or final grammar acceptance. At B8, N16 residents, age-first grouping touches 99.6% and 99.8% of output tiles on average. Sorting broad masks together online lowers those fractions to 58.6% and 57.2%, a 12.74% and 9.83% improvement in normalized weight traffic. Further buffering of projected rows gains at most 0.13% versus sorting in the same panel, with tail-latency risk. Separate tests at B=N=8 find that packing singleton runs gains 2.8% and 2.7% in the mixed panel relative to eager execution. Letting the eager comparator use 16 body slots erases most of that opportunity.

This uses one model-body weight read per invocation and one read per union of legal 32-row output tiles. Row activation, KV storage and synchronization may dominate. No GPU speed or quality result follows from this test. Exact singleton constraints are preserved only on the admitted trajectories. The broad-mask threshold is fixed at 40%.
