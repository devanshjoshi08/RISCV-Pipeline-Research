# Prospective ranking sensitivity check

Recorded before any panel replay, 2026-12-23 08:10 UTC. This small challenge is intended to falsify the idea that large downstream prediction changes necessarily alter practical ranking. It is a deterministic paired perturbation study. The current direction of individual effects and the winner are unknown for these runs.

* Compare the unmodified PIP and RUNLTS workshop predictor sources, one fresh process per treatment, with their own supplied initial RNG states. Both use an evolving allocation generator that mixes active history. These are two real open predictors. Their capacities and policies need not match.
* Use the upstream CBP scheduler, the controlled two-lane decoder and no wrong-path replay. Use exactly the third adjacent prefix (chunk 2) from member 0 in compress, int, fp, infra, media and web. All six files exist. This is a prospective adjacent-window check with shared programs. It cannot establish independent generalization.
* Each input has 400,000 architectural instructions of warmup followed by 2,000,000 measured. Run a control, then add one cycle once after the first conditional at or beyond ordinal 700,000. Keep fetch-bundle counters unchanged. Choose the intervention from the ordinal only. Pre-trigger direction and timing records must match within each predictor. Architectural PC, ordinal and label sequences must match across all four runs. Every completed pair remains in the analysis. If a run fails, diagnose the failure without substituting another trace, predictor or ordinal.
* Primary outcome is the winner by total measured conditional errors pooled over six equal-instruction windows. Compute PIP minus RUNLTS in both arms. Negative favors PIP. Positive favors RUNLTS. A reversal requires opposite nonzero signs. Ties are separate.
* Secondary outcomes are per-window error winner, pooled and per-window elapsed simulation cycle winner, treatment-induced movement of each signed difference, later changed directions and their net error contribution. Cycles span the first measured fetch through the maximum completion cycle. Pool by addition. Report every window. Do not treat a secondary flip as a primary reversal.
* The fixed panel has 24 runs. There is one native seed per algorithm and one perturbation per input. These can test existence of a reversal for this panel. They cannot estimate a reversal probability or general superiority.

## Inputs

```text
a9868c0810a97cc10f852614999d3427d2235b9c9ac1716037e529e546aedc54  ../scratch/traces/cbp/compress_0_2.gz
72149d3d5c07b47739c7dac063843e139a06accd31ba01ef4a04143ff8dd2be9  ../scratch/traces/cbp/int_0_2.gz
1809be9d61e9308787b8fd41671a730cc26d9b0b91b255e742248e55ed14923f  ../scratch/traces/cbp/fp_0_2.gz
5fe6d9fd5827ac47a677380ad16ab3e42d3d2b18f2107e2439d784776f9b737f  ../scratch/traces/cbp/infra_0_2.gz
66d2fe0a332b40d26f5161c523d4fea328776f52581c22986c86ac1c79f3f393  ../scratch/traces/cbp/media_0_2.gz
dd000565f48db89643734af0a3aaa700ec3f7bc3aafedaf4deb5126240339309  ../scratch/traces/cbp/web_0_2.gz
```
