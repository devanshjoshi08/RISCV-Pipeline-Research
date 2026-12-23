# Direct projection pilot

Frozen at 12:08 UTC. The timing case studies K=1 TLC with an exponential race and early termination. The score path uses finite 24-bit categorical tickets for token sampling via the parent implementation, multiplies logits by 1.25, evaluates confidence from the raw softmax at the selected token, and rounds confidence to an integer in [1,2²⁴]. Random orders, exponentials and tickets pre-exist. Reuse the same tickets for all policies within a rep, with randomized dispatch and forced fallback and success warmups.

Time from gathering projected positions out of a prepared hidden matrix through reading winner and confidence on CPU. Exclude the common transformer body, end-to-end decoding, randomness setup and tokenization. Dense scores every masked position in one projection. Tiled projects all positions using fixed-size R matrices, in one launch graph. Lazy uses that shape and a second dispatch only when the first R candidates cannot determine the winner. Tail combines missing positions in one fallback matrix regardless of shape. Check selected position, token, confidence and per-row differences vs dense, plus bitwise equality between lazy and tiled outcomes. Dense can be a stronger implementation even when the underlying arithmetic is slightly different. Use the GPU interval specified by the team. Run from this directory.

## Frozen head observations

```sh
sh bench.sh
python3 bench_score.py bench16.csv bench32.csv > bench.txt
MLX_ENABLE_TF32=0 sh ../../order/python.sh bench.py 24 1 --float > float16.csv
MLX_ENABLE_TF32=0 sh ../../order/python.sh bench.py 24 0 --float > float32.csv
python3 bench_score.py float16.csv float32.csv > float.txt
```

[Initial ticket implementation](bench.txt) runs 24 paired replicates per state size and precision, shuffled arms, 3 passages rotated. At m=64 the R16 test averaged 1.62 ms vs 3.92 ms dense for FP16 and 4.85 vs 7.70 for FP32. At m=96 initial FP16 timings are unusually large even for 16-row passes. The [floating CDF control](float.txt) draws new masks and tickets and reverses the size schedule. At m=64 it achieves 1.50 ms vs 2.75 FP16 and 3.45 vs 4.94 FP32. At m=96 FP16 1.56 vs 3.24 and FP32 4.47 vs 9.24. Treat these as a work proxy. Every R16 row matched the measured token and confidence of the dense arm, including viewed rows on fallback. R8 FP16 could differ even in the selected confidence. Tiled and lazy match all compared rows by assertion. Distinguish the dense floating CDF's numerical law from the mechanically monotone 24-bit CDF.

## Full decoder timing protocol

Locked 12:13 UTC. Reuse model, switch to fresh seeds and six fixed source passages. Use the first 16 or 32 input tokens including BOS, fill all remaining 48 or 96 positions with the K=1 sampled-token confidence rule. No clock truncation or EOS early exit. Compare a dense fused MLX step versus the sparse first 16 keys and replay, with the same sorted priorities and token tickets. Every active set is padded to a multiple of 16 projected rows to stabilize the matrix shape. Inactive labels cannot win. Use MLX float16 weights with TF32 disabled and the same floating CDF as the strong projection control. This is a finite approximation to the real-valued algorithm. Check every committed position, token and confidence relative to dense at synchronization interval 32 and store digests and diversity.
 
- Dense 8 and 32 compute all remaining rows in each step.
- Sparse 1 and 8 use R=16. The GPU continues optimistically and checks certificates at each synchronization boundary. On any failure return to the first uncertain prestate and run a full dense step with the same random tape.
- Keep 8 retains the hidden activation at every optimistic step in that interval and repeats only the dense vocabulary head on recovery.
- Adaptive 8 uses R=32 when m>64 and otherwise R=16, replaying the whole step on failure.

Time the model body, active selection, sorting, projections, categorical choices, dispatch, recovery and CPU copy of final state. Exclude setup, untimed warming of each compiled step width, prompt tokenization, random tapes, digest and postprocessing. Include outputs copied from the GPU at interval boundaries for all arms. Shuffle strategy order for each passage. Treat six inputs as a paired diagnostic, with no independent timing sessions or reference model quality claim.
