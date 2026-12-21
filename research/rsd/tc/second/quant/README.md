# Can a simpler readout retain the benefit?

Changing the stored word was expensive. Here the native 64-bit register and all speculative checkpoints remain literal. The [two readouts](patch.py) replace only the 32-bit table input, on both prediction and training. All inputs in the [plan](PLAN.md) were already exposed. A separate [confirmation test](../blind/PLAN.md) freezes the primary contrast before any runs on the supplemental programs.

* **Literal** keeps bit 31 literal, omitting the marker for lengths 24 to 31. The low 32 bits remain raw when the current suffix has period-12 length n < 32. Otherwise the seven bits at positions 24 to 30 are XORed with 159−min(n,63). The resulting short view is never the stored state.
* **Quantized** XORs bit 24+i with the threshold n ≥ 33+4i for i from zero to seven. It keeps the raw 32 bits for n ≤ 32. The output distinguishes nine ranges at a fixed periodic 32-bit suffix. Every remaining position after 61 has the same effect. A pair of different raw words can still have the same projected key.

| Cycle change against the same raw-history backend | 45 programs | Nine programs | Permutations | Redistributed | Text |
|---|---:|---:|---:|---:|---:|
| Literal | −0.008% | −0.165% | −0.385% | −0.497% | −0.050% |
| Quantized | −0.046% | −0.101% | −0.281% | −0.437% | −0.017% |
| Literal with full loop | −0.156% | −0.192% | −0.375% | −0.497% | −0.082% |
| Quantized with full loop | −0.022% | −0.087% | −0.169% | −0.437% | −0.029% |

[45 comparisons](old45_summary.csv) · [Nine comparisons](new9_summary.csv) · [Three data families](data_summary.csv) · [Logic and limitations](../quantcost/README.md)

The literal and full-loop pairing improves 26 of 45, ties on 12 and loses on seven. It improves five of nine and ties on four. On each cohort, omitting any one program retains a small advantage. Median changes are only −0.005% and −0.006%. Literal alone adds 164 direction errors on the first 45 even as cycles improve slightly. Both short readouts are weaker on average than the full original projection in ordinary TAGE on the first 45 and on the nine. Four text inputs cannot establish robustness outside these fixtures. The [mapped views](../quantcost/summary.csv) still exceed native history delay.

Run here with the [core setup](../core/README.md). Use new absolute output directories Q and DEST and the three existing input directories. The 13 perturbations include a repeated unmodified control, which the verifier requires to match the original nine-program row.

```bash
bash run.sh "$Q" "$BATCH" "$NINE" "$DATA/batch"
mkdir "$DEST"
for group in old45 new9 data; do
    python3 -B analyze.py "$group" pack "$Q" "$DEST"
    for t in results summary; do python3 -B analyze.py "$group" "$t" | cmp - "${group}_$t.csv"; done
done
```
