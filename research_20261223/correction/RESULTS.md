# Native register names and comparative timing

> **Superseded for performance interpretation.** The DPC4 Berti prefetcher in these runs can evaluate shifts outside the 64-bit range. Preserve these exact executable observations for diagnosis only. Use the [bounded replay](../valid/README.md) for comparisons involving data prefetch. No-prefetch and independent input checks are unaffected.

[Hypotheses, precedents and sampling](PROTOCOL.md) · [All paired estimates](summary.txt) · [Independent audit](../audit/REG_RESULTS.md) · [Pin evidence](../literature/pin.md)

The DPC4 simulator can give materially different estimates of a prefetcher's effect on the same instruction and address stream when a source register ID is changed to name the producer of the bytes it reads. The direction and the mechanism both vary. Selected examples below. All ratios use measured IPC with the small retirement overhang included.

| Workload, first interval | Change in cycles per instruction without prefetch | With prefetch | Prefetch speedup from raw IDs | From byte map | Difference (points) |
|---|---:|---:|---:|---:|---:|
| GMS triangle | +27.04% | +12.32% | 41.62% | 60.18% | +18.56 |
| GMS serial Danisch | +16.85% | +11.31% | 2.67% | 7.77% | +5.11 |
| Ligra Triangle | +19.17% | +2.08% | 96.44% | 129.33% | +32.90 |
| Ligra CF | +13.11% | +3.43% | 35.78% | 48.50% | +12.72 |
| Ligra BellmanFord | −0.50% | +0.24% | 179.98% | 177.91% | −2.07 |
| perlbench 210B | +14.78% | +11.32% | 4.32% | 7.57% | +3.25 |
| cam4 573B | 0 | 0 | 0.007% | 0.007% | 0 |

Across 17 GMS and Ligra follow-ups, nine shifts exceed +1 point and two are below −1. All pilot bijections give identical complete ROI digests in both configurations. No four-operand overflow or stack alias occurred in the tested remaps. Parent coalescing can disagree even on the direction of a change. On mcf the prefetch speedup is 135.26% raw, 140.94% coalesced and 133.85% byte-aware. [Zero idioms and operand ambiguity](../interactions/aliases/checkpoint.md) prevent treating the byte model as hardware ground truth. Existing IP and flag handling, mixed widths, split register costs, unknown instrumentation, potential address truncation and the short windows materially limit extrapolation.

## What moved the estimate

On GMS triangle, mapping bytes added 513,802 cycles without prefetch and 165,239 with it. The respective changes in the sum of decode-transfer to release time over the same 41,191 completed conditional errors were +514,599 and +164,984. LLC load misses were 6,274 vs 6,274 and 1,721 vs 1,724. Early release at decode transfer reduced the difference in prefetch effect to +3.86 points. A disjoint second interval gave +17.32 points under ordinary release and +3.56 under early release. Varying the physical register supply from 192 to 512 yielded +12.64 to +21.25 points. Independent reservation controls changed no cycle counts on the three cases tested.

The [IP bypass](ip.diff) removes readiness waits for the instruction pointer **after** allocating its source, preserving the raw name and all destination writes. Under this sensitivity check:

| Workload | Ordinary difference (points) | Release at decode transfer |
|---|---:|---:|
| GMS triangle | +19.19 | +1.64 |
| Ligra Triangle | +46.88 | +39.43 |
| Ligra CF | +14.43 | +14.24 |
| GMS serial Danisch | −2.66 | +1.78 |

On hits in the decoded instruction buffer, transfer can be delayed by dispatch and ROB pressure. A branch-block counter can include this waiting. The independent no-conditional-stall experiment retains 229,189 additional no-prefetch cycles on Ligra Triangle, so the first workload's branch-mediated explanation does not transfer. No direct ranking or published result is challenged by these checks.

## Rebuild

Run from research_20261223 after [input preparation](../inputs/README.md). The build fetches the pinned simulator and two pinned headers into ignored scratch. Local toolchain used Apple Clang and Python 3.15 with Homebrew fmt and xz. Keep the unguarded executable out of primary comparisons. Only the unscheduled change from [the scheduler guard](unscheduled.diff) is active in the main panel. For the first interval monitor, verify the same complete JSON ROI digest as the uninstrumented guarded panel.

```sh
python3 -B correction/build.py
python3 -B correction/guard.py
python3 -B correction/panel.py --jobs 2
python3 -B correction/panel.py --tag graph --only-byte --jobs 2 --cases $(awk -F, '$1 ~ /^(GMS|Ligra)-/ && $1 !~ /triangle_count/ {print $1}' inputs/Graph_prefix.csv)
python3 -B correction/monitor.py
python3 -B correction/mediation.py --pilot
python3 -B correction/mediation.py --skip 1008192 --tag triangle2 --prf 288 --jobs 1
python3 -B correction/ip.py
for x in 'gms GMS-gms.triangle_count.soc' 'ligra Ligra-ligra_Triangle.com' 'cf Ligra-ligra_CF.com' 'dan GMS-gms.k_clique_list_danisch_serial.soc'
do
    python3 -B correction/mediation.py --tag "ip_${x%% *}" --case "${x#* }" --bypass-ip --prf 288 --jobs 2
done
python3 -B correction/summary.py pilot graph triangle triangle2 ip_gms ip_ligra ip_cf ip_dan
```
