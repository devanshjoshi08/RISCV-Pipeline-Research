# Reuse of branch structure across code regions

Hypothesis: repeated templates, thunks or JIT code could predict an unrecognized taken branch's position, kind and new relative target from the preceding stream. This must succeed at a distinct PC and target to be interesting. [Fetching Instruction Streams](https://upcommons.upc.edu/server/api/core/bitstreams/1ef69422-ead9-4990-af24-c0cf9ae39702/content) already predicts stream ends with an address and prior absolute starts. PC-agnostic direction features are in the [CBP25 code structure correlator](https://ericrotenberg.wordpress.ncsu.edu/files/2025/06/cbp2025-final27-Cai.pdf).

Run from research_20261223 after preparing inputs. Needs clang or g++ with C++20 and Python 3.14+ with compression.zstd.

```
python3 -B frontend/extract.py server > frontend/server_census.csv
python3 -B frontend/extract.py spec26 --limit 1800000 > frontend/spec26_census.csv
python3 -B frontend/transfer.py
```

Each row in the transfer CSV counts dynamic events after 500k warmup. The baseline is an idealized 8-way, exact-PC hashed LRU BTB updated on every taken branch. L1-like 128 and larger sizes are separate caches. No speculative paths, real lookup blocks, partitions or timing are modeled. Prior history consists of 0–4 taken edges, each with byte span from previous taken target, branch type, and a displacement for direct types. Non-taken branches are part of the span. Reset context on gaps and intervals longer than 4096 bytes. Hashing uses 64 bits. The lookup uses only earlier edges but updates instantly after observation. A hit requires exact span, type and displacement. First-taken is relative to trace start. Different-page means distinct 4 KiB pages of the source branch. Direct jumps, direct calls and conditional branches are scored. A matching displacement at a different PC also implies a distinct target.

The prior_remote field asks whether **any** earlier occurrence of the exact joint history and outcome had a source on a different page. This is a set-membership oracle. Last_remote_hit counts just the latest exemplar of that history. Both metrics are restricted to direct misses, with no costs for false triggers or resource limits. Server mean with one-edge history and 8K BTB is 0.0606 oracle matches and 0.0180 last-exemplar matches per thousand instructions. The latter becomes 0.0013 on SPEC26. History length four increases same-PC reuse to 33.33/ki on 128-entry server misses while lowering remote matches to 0.099/ki. This rejects the narrow direct-transfer priority. Coarser signatures are not ruled out. Most 8K misses on this sample are first-taken events. Longer samples are necessary for a warm picture.

The next comparisons must include the [Phantom BTB temporal grouping idea](https://www.eecg.toronto.edu/~moshovos/research/phantomBTB.pdf) and [BTB-Ferret alternate-path prefetching](https://github.com/yongjiehuang/BTB-Ferret/tree/4a803b7ad4739436d297d68634409def0d5149a8). L1 misses on the correct path alone do not imply exposed cycles.

## Temporal placement and demand residency

From the research directory with input prefixes prepared, run

```
python3 -B frontend/extract.py gtrace_v2
python3 -B frontend/placement.py server spec26
python3 -B frontend/residency.py server spec26 gtrace_v2
```

The placement experiment rearranges L2 entries for successive L1 misses. It separates hits from adjacency and co-residence, without charging access time, reverse lookup or extra write bandwidth. On the 14 server samples, 36.94 of the 47.84 L2 hits per thousand instructions are in the upper address half for 128-entry L1. Even a single repeated episode contributes materially. See [episode hashes](../audit/btb_episodes.csv) and [independent attribution](../audit/btb_audit.csv). Hash functions differ between placement and residency. Rates should only be compared within a script.

Residency adds a 16-entry prefetch buffer, stale slot checks, nominal payload and directory costs against 8,192 L2 targets, and additive delay at the prediction source, with 32-byte fetch runs. Illustrative equal-trace means for 128-entry L1 follow. Units are additive correct-path prediction delay per thousand instructions. These are **not** cycles saved on an out-of-order core.

| Source | Base | FIFO 8 | Rotate 8 | Successor | Ideal history 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Server | 153.60 | 93.19 | 87.13 | 68.84 | 76.34 |
| SPEC26 | 63.42 | 23.97 | 27.51 | 26.16 | 21.46 |
| GTrace v2 | 68.46 | 59.86 | 62.23 | 50.98 | 57.83 |

FIFO and rotation have 5,248 and 4,480 entries, respectively, with 4 extra cycles on L2 hit. Rotation requires about 95 writes per thousand instructions on servers. Successor has 6,592 entries, 3 extra cycles, and optimistically launches a second read at miss time. Ideal history uses a 4,096-item log with 5,120 targets and unrealistically cheap grouped reads. The internal PHANTOM enum refers only to this optimistic index experiment. It does not implement [Phantom BTB](https://www.eecg.toronto.edu/~moshovos/research/micro2008-paper198.pdf). Free metadata variants illustrate how cost assumptions can change the outcome. No direction errors, full block BTB, predictor bandwidth arbitration, overlap with queue slack, or real wrong-path effects are simulated. Avoid a performance conclusion from these screens.

[Back-annotation](https://patents.justia.com/patent/12650846), [BTB-Ferret](https://dhschall.github.io/assets/pdf/BTB_FERRET_MICRO26.pdf) and [unified fetch prediction](https://ease-lab.github.io/ease_website/pubs/UFP_YARCH25.pdf) substantially constrain novelty. Deprioritize standalone chronological layout or successor pointers. Genuinely joint delivery or addressing exposure at the queue would require a stronger simulator.
