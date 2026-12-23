# Full decoder results

[Protocol frozen before first run](BENCH.md). Run from the parent interactions directory.

```sh
shasum -a 256 -c perm/prebench.sha256
sh perm/full.sh 6 981137 score > perm/full.csv
python3 perm/full_score.py perm/full.csv > perm/full.txt
python3 perm/fidelity.py perm/full.csv
```

[Paired observations](full.csv) and [summary](full.txt). Twelve passage/length pairs, each with six randomized strategies and the same tape of exponential clocks and categorical tickets. Every arm matched every committed position, token and confidence and the final sequence digest. At T=64, 48 reveals, FP16 MLX dense checking every 32 events averaged 237.3 ms. R16 checking every event took 253.4 ms (0.936×). Dense checking every eight events took 243.5 ms. R16 optimistic eight-event batches, replaying the body on a miss, took 327.8 ms and used an average 68.8 body calls. Retaining hidden activations on the same schedule took 315.5 ms.

At T=128, 96 reveals, dense checking every 32 events averaged 747.3 ms. R16 checking every event took 716.5 ms (1.046× geometric speed, paired resampling interval 0.986–1.113, faster on 3 of 6 cases). This reduced rounded rows by 59% but needed eight extra body calls and 104 host checks on average. R16 optimistic groups took 998.6 ms or 980.2 ms with hidden retention. R32 above 64 remaining masks and R16 below reduced the retry count from 8.0 to 3.67 and averaged 780.8 ms. Passage-level resampling describes this small panel and does not control clock drift or software contention.

## Guard test

Frozen after the primary run at 12:17 UTC. New seed, same six texts and lengths, MLX log-sum-exp to recover sampled-token confidence instead of materializing a second softmax. Compare dense 32 and sparse 1 against retaining hidden activations, checking after one event with 16 or 32 rows projected, or after three events with 32 rows. All three new arms switch to dense processing of the last 32 remaining positions in a single dispatch interval. The score and log-sum-exp paths need not give identical integer confidence weights near a rounding boundary. Compare within each path separately.

```sh
shasum -a 256 -c perm/preguard.sha256
sh perm/guard.sh > perm/guard.csv
python3 perm/full_score.py perm/guard.csv > perm/guard.txt
python3 perm/fidelity.py perm/full.csv perm/guard.csv > perm/fidelity.txt
```
