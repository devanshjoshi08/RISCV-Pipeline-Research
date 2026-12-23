# Allocation evidence at finer granularity

2026-12-23 08:28 UTC. The eight-vector per-PC profile in the branches lane has substantial area cost. A shorter summary indexed by PC and shortest history could avoid eviction by unrelated histories at the same static branch and concentrate storage on the relevant predecessors. Compare this idea with equal-bit PC-only storage, both polarities vs just last, exact unbounded per PC, the original 128-row design, same-label and delayed controls. Use baseline *physical* allocations and a forward walk to diagnose disagreement between a candidate history and a previous opposing outcome. Then test opportunities in feedback with pinned TAGE-SC-L, before more expensive hardware work. Record associations separately from intervention.

Discovery uses the nine prior seed pilot windows. Pooling within a trace family first, with simultaneous comparison of each case and omission of top contributors. Evaluate later on other named windows. No access to additional CBP members ≥3. Beside prior branch work, check whether different histories or aliasing in the physical bank (TAGE's logical histories share SRAMs) change context matching in ways that invalidate the proposed control. Probe only *recomputed* indices from saved histories. Prediction metrics come from prediction-time indices and decisions. Zero-layout changes required for the baseline control.

### Ordered sketches, transfer screen · 08:37 UTC

All 13,537 pilot allocated candidates with an exact match against a prior opposite occurrence within four sightings also match every shorter active representative for that witness. Only 20 match the longest, which will always remain enabled. Prefix monotonicity is an observation. No universal property of hashed tags is assumed. Compare sketches by requiring consecutive equal fingerprints from the shortest length. Stop at first mismatch. Use the latest snapshot for each polarity.

Freeze key3 (128 total rows two ways, 12-bit tags mixing PC and shortest history, 3 bits per remaining group, 11,072 bits total) and key1 (256 rows, 10-bit tag, two bits per remaining group, 15,488 bits). Additional comparators use the PC alone and retain one additional group in each snapshot, or use the same polarity for matches. Six policies plus unmodified control on 37 prefixes excluded from this pilot but several studied in the branches lane. Evaluate a native generator and a macro/phase/site-keyed generator, each seed 0. Measure pooled errors, within-case changes including losses, both absolute and relative. Do not declare a causal advantage for keying with short history unless it consistently beats PC alone. Flag dependence on long server cases. Cheap screen charges no timing, ports, or removed banks. PC-only comparator pc1 is above 2 KiB. Logical row bits including replacement state are reported in the CSV.

### Primary results

Reproduce from research_20261223 after preparing [stability](../stability/README.md) inputs.

```
python3 -B witness/record.py --jobs 2
python3 -B witness/provenance.py
python3 -B witness/screen.py
python3 -B witness/active.py --jobs 2
python3 -B witness/active.py --extra --label transfer --jobs 2 --policy 8 9 18 19 20 21
python3 -B witness/active_report.py
```

Every pilot baseline prediction file matches the original SHA. Allocation owner maps are keyed by the actual index within one of two shared physical arrays. A hit is an observed longest provider read at fetch, a subset of all potential uses. Its raw forecast may be ignored. First uses are censored by ROI end and physical replacement. The 13,537 exact-match allocations were read as a provider 61.3% of the time against 32.4% for 105,773 others. When used, first raw direction agrees with that future label in 42.6% vs 57.2% respectively. The closest (≤8 intervening conditional positions by ordinal difference) are especially likely to reverse, 13.9% repeating the allocation label, but these entries can still be useful eventually. These are associations conditional on baseline allocations. The shorter-key comparisons use a *single* matching prior observation for the entire prefix.

The transfer test scores 259,496 native errors. Key3 saves 4,829 (29 wins/7 losses/1 tie), PC3 4,434 (31/4/2), same-polarity key3 loses 302. On the separate event-keyed generator, key3 saves 4,750 of 259,463, PC3 4,175, same-polarity key3 loses 283. The difference between key3 and PC3 is 17 wins/18 losses with median 0 on native trajectories. It is unsafe to claim general superiority of prefix indexing. For key3 the group native savings are 2,398 GTrace, 1,969 server, 462 SPEC26. Two-bit key1 is similarly competitive at higher cost. The PC-only two-bit control pc1 is 16,512 bits including replacement state, 128 bits above 2 KiB. Larger storage and recurrence-based comparators in [branches](../branches/checkpoints.md). Independent CBP full scheduler evidence for the different four-vector design [here](../audit/B11_RESULTS.md). No hardware-costed throughput evidence for this sketch yet.
