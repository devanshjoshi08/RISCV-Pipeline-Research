# PIP and RUNLTS under macro-level SIMD publication

Run `python3 -B simd_rank.py >simd_rank.csv 2>simd_rank.log`, then `python3 -B simd_rank_score.py >simd_rank_summary.csv`. Same hardware controls as SIMD_RESULTS.md with corrected resource and B/C checks, fixed two-lane cracking, archived predictor sources overlaid by digest, unmodified native randomness, no delayed-cycle treatment. The 24-byte conditional records agree on all PCs, labels and architectural ordinals across policies. PIP minus RUNLTS signed gaps are:

| Window | Errors immediate | Errors held-max | Cycles immediate | Cycles held-max |
| --- | ---: | ---: | ---: | ---: |
| media_0_0 | 105 | 247 | 2,180 | 5,841 |
| fp_2_0 | 237 | 264 | 4,981 | 5,602 |
| compress_0_0 | −1,292 | −1,253 | −8,730 | −7,701 |
| web_0_0 | 298 | 82 | 22,042 | 13,250 |
| Pooled | −652 | −660 | 20,473 | 16,992 |

No individual or pooled error/cycle comparison reverses. The correction changes 5,092 PIP and 5,378 RUNLTS decisions, with substantial offsetting changes. Absolute timing sensitivity is distinct from predictor ranking. Each trajectory is one native seed on a deliberately affected, four-window diagnostic panel. Neither the aggregate balance nor gap movement is an unbiased predictor comparison.
