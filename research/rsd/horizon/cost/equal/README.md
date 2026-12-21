# Matching each block's oracle access count

**The benefit persists as an oracle diagnostic.** Duration ranking used 7,596,345 simulated cycles versus 7,643,252 for miss-count ranking. The reduction was 46,907 cycles (0.61370%), or 0.67552% excluding web. Cost used fewer cycles in all ten non-FP windows. Both FP windows tie because their selected ordinals match exactly. Four of six pooled categories cleared the 0.25% threshold, with infrastructure narrowly over at 0.25594%. Integer and media accounted for 36,359 of the 46,907 cycles. Excluding the final zero-instruction timing tails changes the difference to 47,118 fewer cycles. This passes the narrower feedback gate. The earlier broader test remains negative.

Of 720 measured blocks, 159 originally had unequal volumes. Both routes now select 316,161 events, sharing 265,622 exact ordinals. Cost ranking forced 15,479 corrections versus 16,137 and left **494 more** final direction misses (59,138 versus 58,644). See [window runs](runs.csv) and [category totals](summary.csv). Thirteen changed route masks required new simulations. The other eleven have identical selected ordinals and verified original logs. The executable reads only the selected route bit during interventions.

## Intervention

This [follow-up](PLAN.md) reuses the 16-PC count and duration rankings in [the original experiment](../FEEDBACK.md). For each block of 4,096 conditional predictions after warm-up, including the final partial block, take the smaller of the two selected populations after the 512 cap. Keep precisely that many earliest matching predictions from each route. This matches volume within every block. PCs, overlap, ordering, correction opportunities and the predictor states resulting from earlier forced directions can still differ.

The budget requires future block counts, the ranking uses the frozen stock path, and each selected instruction receives a perfect direction. These are three distinct oracle assumptions. The experiment measures a simulator intervention on exposed, related windows. It provides no estimate of deployable speedup or power.

## Reproduction

Run `python3 -B check.py` offline in this directory. The archive contains all 24 simulator logs, hashes and paired selection masks. Per ordinal, bits 0 and 1 are the original count and cost flags and bits 2 and 3 are the matched flags. The checker rebuilds original block sizes using the ranked site statistics, verifies the earliest selected ordinals against both original masks, checks warm-up, stock logs and measured branch totals, and reproduces both CSVs. It cannot reconstruct PC identity from masks alone. The executable checks sequence numbers, PCs and outcomes against the actual traces.

For a fresh run, use the tested executable and original schedules from [the parent driver](../run.py). Supply the two sets of verified gzip windows. The runner checks the executable digest, uses at most two workers, and writes only into the new external directory. The final command rewrites the evidence and CSVs.

```sh
out=$(mktemp -d /tmp/equal-schedule.XXXXXXXX)
python3 -B run.py "$IDEAL" "$out/work" "$EARLY" "$LATE"
python3 -B check.py --write "$out/work"
```
