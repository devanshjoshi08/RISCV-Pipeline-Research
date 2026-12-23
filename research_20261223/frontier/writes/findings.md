# Byte restoration screen

Run from this directory on the [checksummed inputs](../../inputs/README.md).

```sh
make census reverse
python3 run.py prefix > first.csv
python3 run.py phase2 > second.csv
python3 view.py first.csv 32
python3 view.py second.csv 32
EXE=./reverse python3 run.py prefix phase2 > reverse.csv
python3 revview.py reverse.csv
```

- Highest-weight SPEC26 v2 prefixes from 14 programs plus 12 secondary prefixes from the same programs, 300k warm + 1.5M scored macro-instructions each. Trace memory events serialized reads before writes in record order, no coherence, no atomics annotations, no PA. All repeated read bytes agree with last observed bytes, even in warm-up. This is a trace sanity check only.
- Census models 8-way LRU, 64B lines, 16–1024 KiB, write-allocate, demand events only. Count evictions in the scored interval, no end flush. Prefix-cold unknown old bytes are conservatively changed. A silent store preserves every byte immediately. A restored line has a known original for every dirty byte, at least one change, and all originals at eviction. Immediate tracking marks only bytes that ever differ under the same unknown-byte rule. Incremental restoration gain is the payload of 8B dirty sectors saved over immediate tracking, divided by 64 × (misses + dirty evictions). This denominator is the uncompressed reference, excluding headers and coherence.
- Per-prefix medians 31.67% and 25.74% of total stores proven immediately silent. At 32 KiB medians only 0.42% and 0.46% incremental restoration payload. CPython restores 79.17/90.41% of dirty lines but dirty evictions per thousand are just 0.95/0.10. SQLite is phase-sensitive. [Temporal silence](https://pharm.ece.wisc.edu/papers/asplos2002_final.pdf) and [dirty-line restoration](https://patents.google.com/patent/US20080052469A1/en) are established.
- Separate trajectories restrict candidates to exact aligned 1/2/4/8B stores. Any store of a different shape in the enclosing eight bytes terminates history. A pair is an increment and decrement in either order matched by a depth-128 per-word stack, cleared by any nonunit update. Only pairs entirely inside the scored region count. Separate greedy reversal counts use two consecutive stores A→B→A with A≠B and no store reused. Totals use pc=0, up to eight PCs with highest unit counts also shown. Across the 26 prefixes, median 8.1 unit writes and 0.7 matched unit pairs per thousand, just 0.1 pair closing within 128 macros. CPython 21.4/23.4 unit writes but just 0.7/0.9 unit pairs within 128 macros. Other immediate reversals are more frequent (8.8 pairs median across all types), but only 0.7 pair with no intervening word read. RMW counts require all updated bytes read in the same macro, after predecessor store. No ISA or refcount semantics inferred.
- Little broad case for a special reversible update path from this evidence. A compact dirty-sector baseline or software changes to a specific runtime are stronger first controls. No hardware, performance or cross-benchmark claims.

## Store pressure and partial allocation

From this directory, using the same SHA-checked 1.8M prefixes but **600k warm-up** for comparability to [cut](../cut/findings.md). No claims of silicon measurements.

```sh
make pressure mask fragments
EXE=./pressure WARM=600000 python3 run.py prefix > pressure.csv
EXE=./pressure WARM=600000 python3 run.py phase2 > pressure2.csv
for mode in TRAFFIC SPLIT PAIR DYAD TIMELINE PACK; do
  case "$mode" in
    TRAFFIC) result=traffic;; SPLIT) result=split;; PAIR) result=pairs;;
    DYAD) result=dyads;; TIMELINE) result=chronology;; PACK) result=packs;;
  esac
  env "${mode}=1" EXE=./pressure WARM=600000 VERIFY_PACK=1 python3 run.py prefix phase2 > "$result.csv"
done
./mask > mask.csv
./fragments > fragments.csv
python3 queueview.py pressure.csv 64 0
python3 queueview.py pressure2.csv 64 0
python3 trafficview.py
python3 splitview.py
python3 pairview.py
python3 dynview.py
python3 chronology.py
python3 packview.py
```

- Use SP_ENGINE=1, WA_CACHE=2, exact last-store RAW dependence per byte for each demand and assumed full forwarding if all required bytes were written since the line's RFO, including multiple stores. First 14 no-capacity runs match the separate [memory replay](../../memory/data/writecheck.sp1.csv), including demand-only scheduling under mode 4, posted-RFO graph mode 2 and store miss counts. This agreement is limited to a shared architecture model. For split-line accesses the cache lookup uses only the first virtual line. There are no wrong paths, physical lines, translation misses, coherent ownership changes, partial alias replays, hidden fences, atomics, PRF or execution-port constraints. x86 combined data and address readiness remains an approximation.
- Each store allocates at rename or retirement in integrated and postcommit-only screens respectively, releasing a cycle after in-order global drain. Drain at the latest of retirement, previous drain, the drain two stores earlier + 1 and line availability. No hidden penalty to launch request. A store misses at assigned nominal latencies 13/42/170 starting at store completion − 1, plus 1 for load+store macros. A prior outstanding allocation can delay younger hits. The optional isolated RFO slot control assigns oldest requests first to the earliest free slot, independently of demand resources and without prefetch. Queueview 'now' ignores ownership delay at drain only, retaining original demand readiness. 'omit' assumes instantaneous RFO when no prior bytes of a first-store allocation are read before eviction. 'full' at the right of the printed table adds full overwrite as a condition. Traffic 'mask' caps qualifying no-old-data service at 42 cycles. These are optimistic limits. Real private caches generally require write authorization.
- At 64 integrated entries ideal release saves 2.45/1.17% per-window mean and 1.06/0.19% median projected time. At 96 entries on the first 14 the mean falls to 0.96%, with only a 64-entry post-commit limit 0.47%. In the first VPR prefix 23.16 RFO/KI, effectively all partial updates with no old bytes consumed. Instantaneous release saves 15.50% there. Ideal combining of contiguous same-line stores from rename (without knowing EAs) saves 17.41% there, leaving 0.16% selective no-data gains. Eight finite RFO slots produce a residual effect of 35.67% on this prefix alone. Weak cross-program evidence for targeting RFO latency alone. [Write policy alternatives](https://mslcourses.org/CS6461Reference/Cache/12_write.pd.pdf), [TUS](https://webs.um.es/aros/papers/pdfs/jcebrian-micro24.pdf), [coalescing buffers](https://patents.google.com/patent/US20240037036A1/en).
- Split clocks an independent precommit cap at rename and postcommit limit at retire, with optional ideal same-region retired adjacent coalescing. Flex models reusing a physical integrated slot on commit of a contiguous successor, still draining each store separately. Pack in split.csv is an optimistic region oracle before address generation. Hypothetical 16B flex saves 1.20/0.34% vs +16 ordinary entries 1.58/0.97%. Explore physical packing of speculative stores while retaining distinct visibility.

See [packing and its stronger row-size controls](packing.md) for the follow-up and demotion.
