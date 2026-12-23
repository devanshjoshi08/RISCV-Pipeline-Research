# Sorted-stream comparisons and software controls

## Reproduce

From interactions, on Apple Silicon with the local headers in Makefile. Additional trace prefixes and public edge files remain ignored under merge/.tmp. extra.csv and graphs.csv record exact URLs and SHA-256 hashes. Restrict graph input to anonymous edge pairs.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 merge/download.py
python3 merge/graphs.py
make merge/scan merge/bounds merge/native
python3 merge/run.py scan scan.csv graph,extra,spec26,spec17
python3 merge/score.py
python3 merge/run.py bounds bounds.csv graph,extra
python3 merge/bounds_score.py
python3 merge/native.py
python3 merge/native_score.py
otool -tvV merge/native
```

## Trace scan

DPC4 Graph prefixes include five GAP, eight GMS and ten Ligra samples. We added all 17 remaining published GMS slices of triangle_count, k_clique_count_set_based, k_clique_star_list and maximal_clique_enum_bron_kerbosch on the same Pokec input. All have 150k warm and 850k measured macros. The [suite supports multiple set implementations](https://graphminesuite.spcl.inf.ethz.ch/docs/general/sets/). The hot 2-byte independently advancing load and 4-byte repeated source plus memory-compare forms differ between slices. Slices are not independent workloads. The Ligra Triangle prefix instead uses neighbor-indexed lookup in its sampled hot loop.

scan.cc uses the verified legacy register table and full-parent map from [the alias audit](../aliases/checkpoint.md). Inspect a flags-only producer within five macros before a conditional. Require two different GPR inputs last produced by scalar-looking single-address reads, or one memory comparison with another recent load operand. The latter chooses the latest load among GPR sources and can mistake a base register for data. V1 lacks opcode and width. Limit origins to the prior 256 macros. Combine up to six adjacent comparisons/branches of the same dynamic load pair. Group by register pair (or fused source register) within 64 macros and 128 bytes of code range. Each next address pair must advance exactly one or both pointers by the same unit in 1, 2, 4, 8 or 16. Require four comparison events and a left-only and right-only advance in the run. This is retrospective classification and can miss or misclassify loops. Earlier scan_preboundary.csv misses one follower straddling ROI start in slice 599, corrected in scan.csv. bounds_score.py verifies per-macro and per-event mistake counts now agree.

| Pokec algorithm | Slices | Matching errors/KI | Share of all TAGE errors | Both lines seen in this run | Errors after 16 comparisons |
|---|---:|---:|---:|---:|---:|
| Triangle | 7 | 25.271 | 76.97% | 92.42% | 67.41% |
| k-clique set | 8 | 4.091 | 38.51% | 90.75% | 42.20% |
| k-clique star | 3 | 1.748 | 29.14% | 89.63% | 14.11% |
| Bron–Kerbosch | 3 | 1.534 | 42.89% | 93.94% | 35.43% |

The 95 SPEC17 and 14 SPEC26 controls have zero and one matching mistake respectively. GAP and Ligra have none. Other GMS kernels have two. This looks application-specific.

## Timing screen

engine.hh shares the event classifier and [fixed DAG timing](../aliases/checkpoint.md) with a full-parent map. bounds_score.py checks the raw, full, perfect-direction and next-line times against the original alias runs. Full-line prediction would require bytes that are not present in the traces. Every variant here uses correct future outcomes, no predictor interference, no false overrides, perfectly known loop boundaries and no alignment or speculative recovery error. 'Pair' removes all matching errors. 'Line' also requires both cache lines to have been seen earlier in this run. 'Delay' uses the first demand completion for each new active line, four cycles for setup, and at least two cycles between consecutive same-line pair decisions. Arrival must precede dispatch by five cycles. 'Trigger' also requires a previous misprediction within the run and waits for its completion plus four cycles. Following conditional tests on the same pair share the pair decision. Examining a new line restarts the cursor. 'Next' uses optimistic free next-line prefetching. Report arithmetic mean per-slice speedup relative to the corresponding original or next-line model.

| Algorithm | Pair oracle | Both lines | Delay | Trigger | Trigger over next line |
|---|---:|---:|---:|---:|---:|
| Triangle | 132.81% | 81.10% | 41.21% | 41.01% | 56.70% |
| k-clique set | 37.63% | 29.56% | 14.25% | 14.06% | 15.29% |
| k-clique star | 14.20% | 11.22% | 5.42% | 5.22% | 5.76% |
| Bron–Kerbosch | 10.03% | 8.34% | 4.70% | 4.61% | 5.11% |

Closest controls include [branch runahead](https://hps.ece.utexas.edu/pub/PruettPatt_BranchRunahead.pdf), [vectorized branch injection](https://patents.justia.com/patent/20180173534), [by-software prediction](https://arxiv.org/abs/2305.08317), [Inoue et al.](https://www.vldb.org/pvldb/vol8/p293-inoue.pdf), [IntersectX](https://arxiv.org/abs/2012.10848), [FINGERS](https://nas.iiis.tsinghua.edu.cn/~gaomy/pubs/fingers.asplos22.pdf), [SISA](https://people.inf.ethz.ch/omutlu/pub/SISA-GraphMining-on-PIM_micro21.pdf) and [X-SET](https://soldierchen.github.io/assets/pdf/xset-micro25.pdf). Generating future compare paths from two differently advancing inputs without extra memory traffic is an interesting subcase, but potential beyond optimized software appears limited.

## Native software challenge

native.cc is a single-threaded microbenchmark on an Apple M5, Apple clang 21.0.0, -O3 -mcpu=native. Use [cit-HepPh](https://snap.stanford.edu/data/cit-HepPh.html), [web-Stanford](https://snap.stanford.edu/data/web-Stanford.html) and [soc-Pokec](https://snap.stanford.edu/data/soc-pokec.html). Remove self edges, ignore direction, sort and deduplicate, compact IDs, and orient every undirected edge once. Mode 1 orders by increasing degree, breaking ties by original ID. Mode 2 also relabels by that rank. Mode 0 orients from lower to higher original ID. Scan all outgoing neighbors of selected source vertices, counting the intersection of each pair of outgoing lists. Select every source on cit, deterministic hash samples of about 1/4 on web and 1/128 on Pokec. The sampled sets can differ across orientations. For each algorithm check the total count and sum weighted by edge index against the scalar reference. cit-HepPh gives 1,276,868 triangles under every orientation. The timed kernel excludes graph preprocessing and timing setup.

Compare a three-way scalar loop compiled with conditional selects, a carried two-loop scalar with data-dependent branches, both-pointer conditional increments, 4×4 NEON all-pairs with scalar tail, an adaptive variant with endpoint rejection and gallop at length ratio 32, scalar galloping, and epoch-stamped direct membership. For the latter, assign every vertex a 32-bit stamp and update all neighbors of a source once before probing every neighbor list. Five trials randomized within round, repeating each timed kernel to reach at least 12 ms. Times are medians. The busy machine has substantial variability. Best-kernel max/min ranges up to 2.34 across all combinations so small differences are inconclusive.

| Faster scalar / stamp | cit-HepPh | web-Stanford | Pokec |
|---|---:|---:|---:|
| Degree orientation | 4.64× | 3.02× | 2.83× |
| Degree plus relabeling | 3.94× | 2.83× | 1.88× |
| Input ID | 4.59× | 1.03× | 2.38× |

The adaptive NEON/gallop variant gives 1.22–1.44× for degree orientation and 2.94× for web in ID orientation. In that case high-degree hubs inflate the scalar work to 1,404 comparisons per query. Stamping wins eight of nine combinations and uses four bytes per vertex. These native timings cannot be combined numerically with the modeled committed x86 timings. They demonstrate a strong software alternative that changes the problem entirely. Defer hardware dedicated to these two-stream scalar comparisons. Check temporary membership table traffic and lower-footprint software competition next.

## Sparse membership controls

```sh
make merge/member
python3 merge/member.py
python3 merge/member_score.py
```

For orientation modes 1 and 2, compare epoch-stamp tables of 32, 16 and 8 bits with wraparound resets, a byte table and bit vector cleared by revisiting marked elements, direct and two-way 2048-bucket dictionaries of 21-bit ID and 11-bit epoch with fallback to the bit vector for the entire source on collision, and a 1 KiB single-hash negative filter backed by full stamps. A synthetic scan reads the same neighbor streams but substitutes comparison to a scalar and omits marking. It does not compute intersection and is only an indication of potential under different compilation. Seven rounds in random order. All exact algorithms check both output digests against native.csv. member_score.py reports median process CPU and wall times per probe. See [hardware Bloom filter instructions](https://patents.google.com/patent/US8788766B2/en) for prior art.

The direct dictionary needs the fallback on 9.7%, 25.4% and 16.8% of degree-oriented probes on cit, web and Pokec. Two-way reduces this to 0.018%, 0.279% and 0.085%, but neither beats the byte method. True memberships are 20.3%, 78.1% and 6.3%, so even a perfect negative filter cannot eliminate all probes. Best exact relative to the synthetic scan costs 1.30×, 1.37× and 1.85×. With relabeling, 0.99×, 1.25× and 1.62×. Variability can span 1.1–1.8× for individual variants. The best exact variant is the byte approach except for 8-bit stamps narrowly leading on cit mode 1. Given the prior art and little evidence for robust headroom on smaller working sets, defer ISA-specific set membership and inspect more general dynamic predicate invariance.
