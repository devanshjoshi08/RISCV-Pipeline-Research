# Sparse L1D residency

Disposition on 2026-12-23 is park. Existing granularity controls include [Tag-Split Cache §3](https://people.cs.rutgers.edu/zz124/assets/pdf/ics16.pdf), [Amoeba Cache](https://snehasish.net/assets/pdf/kumar-micro12.pdf), [Spatial Footprint](https://princeton.sanjeev.org/papers/ISCA98/isca98.pdf), [Jouppi’s victim cache](https://course.ece.cmu.edu/~ece447/s15/lib/exe/fetch.php?media=jouppi1990.pdf) and [GPU bypass](https://hzhou.wordpress.ncsu.edu/files/2022/12/ICS_15.pdf). No novelty claim.

Reproduce from interactions with one worker and the checked ../inputs manifests. Prefix and window digests are asserted. 14 SPEC26 v2 first 1.8M macros with 300k warmup, 18+10 CBP25 first windows of 2.4M with 400k warmup. Use each recorded byte count and include crossings. Virtual 64B lines, 32KiB/8-way, in-order reads then writes, immediate fills, no speculative traffic or coherence. A next-line arm probes same-page neighbor on demand read miss, after VC swaps too. Hits of these probes leave LRU unchanged. No interpretation as actual prefetch efficacy or speed.

    python3 splitfill/run.py bound spec26 cbp cbp_extra
    python3 splitfill/score.py
    python3 splitfill/run.py test spec26 cbp cbp_extra
    python3 splitfill/testscore.py

bound.cc tracks original LRU. Evicted V, newcomer N and next refill R of V must all remain clean through their complete observed epochs. R must be a demand load before N is evicted. N and R must have disjoint sectors and N must have a demand hit before R for column both. This excludes easy bypass cases. Rounded 16B sectors give 0.1955/0.2343/0.0425 both per thousand macros (SPEC/CBP/extra). CBP web_0_0 alone has 3.2225. In the no-prefetch arm the subset beyond 9-way LRU is 0.1371/0.1455 in the first two panels. These are opportunity labels under frozen occupancy, with truncated final epochs. Occupancy changes can save other misses. PF m9 tracks a ninth slot with original probe schedule, unlike the separate nine feedback run.

test.cc updates actual replacement. One shadow tag per set may preserve the clean LRU victim’s previously touched 16B sectors in place when disjoint from incoming demand and recent mask union for the newcomer’s PC + first sector (1K untagged histories). Incoming line occupies remaining sectors. Row age is the most recently used member. Any store or missing sector costs a full refill and invalidates the partner. Veto refuses pairs after dirty epochs. Active may select the oldest compatible unpaired row. Veto4 uses up to four extra tags/set, active choice and matching prior masks. Merge4 permits sector writes on already valid parts as a deliberately generous lower bound on store penalties. It needs dirty-sector support, including merging stale lower bytes at refill. Writes to missing parts still refill. Testscore checks exact full LRU demand reads, writes, misses and PF allocations against independent stack representation and the no-PF 9-way results. SHiP is inspired by PC predictors with per-hit increments and unreused-epoch decrements, not a specific published implementation.

Mean reduction of demand + store-allocate fills per thousand macros relative to 8-way LRU. Excludes writebacks. Raw wb and wb16 count dirty evictions and touched sectors separately. No prefetch.

|Candidate|SPEC|CBP|CBP extra|
|---|---:|---:|---:|
|Single spare|−0.1786|0.1005|−0.0451|
|Single spare with dirty veto|0.1177|0.2347|0.0479|
|Four spare with dirty veto|0.2870|0.4277|0.1115|
|Four spare with dirty sectors|0.3034|0.5136|0.1549|
|8-line victim cache|0.4101|0.2852|0.0521|
|16-line victim cache|0.5563|0.4673|0.0902|
|Full ninth way|0.5224|0.8201|0.2544|

Single spare SPEC demand misses improved 0.1213 but store fills worsened 0.3000. A large optimistic four-spare dirty policy beats VC16 slightly in the CBP panels, still behind a ninth way. Spare tag capacity alone is 256 × 36 bits assuming 48-bit tags less 12 offset/index bits, before masks, recencies and predictor histories. Victim cache storage of 16 × (512 + 42) bits is already smaller with the same address assumption. PF arm brings traffic savings in web_0_0 because next-line is especially harmful there. Next-line raised LRU demand misses from 33.64 to 36.81/ki with almost 30 more fills/ki. This is weak justification for extra hardware. No hidden timing or simulator claims.
