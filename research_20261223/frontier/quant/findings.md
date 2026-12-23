# Fixed-rate dense weight decoding pilot

This screen tests compressed weight layouts and exact recovery. It does not measure hardware timing, power, end-to-end inference, or full models. All ratios are equally weighted by matrix fragment. Inputs are public range samples under immutable revisions with per-range hashes, never model code. Keep cached bytes private to this workspace.

## Reproduce

Run in this directory. Pilot used Apple clang 21.0.0 arm64 libc++, Python 3.15 and curl. C++ library shuffle can differ across platforms. The frozen primary wiring is [wire.csv](wire.csv). Cached samples need no network calls. On a new machine, populate the ignored cache first and compare manifests.

```sh
python3 slices.py | cmp - slices.csv
python3 bf16.py | cmp - bf16.csv
make all
python3 panel.py | ./layout | cmp - layout.csv
python3 bf16.py panel | ./direct 4 4 128 32 26 53761
python3 table.py
shasum -a 256 -c pilot.sha256
```

`python3 rerun.py direct_trials.csv` verifies every direct screen serially. With no arguments it verifies all four archives. Selector 26 is the six-bank cycle. Modes 0 and 1 are independently wired rows with pivots reserved or imposed. Mode 2 takes contiguous bit windows as in compressed static functions. Modes 4–9 share one precomputation across several output planes. Modes 12–16 and 22–26 use two XOR levels, with shuffled or fixed interconnect respectively.

## First filter on INT4

Twenty [AWQ matrices](slices.csv) from Qwen 2.5, Qwen 3, TinyLlama and Mistral, 22,151,168 entries. Center on a contiguous set of whole 128-input quantization groups for each projection. [AutoAWQ unpack order](https://github.com/casper-hansen/AutoAWQ/blob/main/awq/utils/packing_utils.py) applies to both packed weights and zero points. Mean marginal histogram entropy 3.659 bits. Center using the existing group zero point modulo 16 gives 3.588. Conditioning on zero and scale octile gives 3.570. This is an empirical histogram diagnostic, with no overhead for tables and an optimistic in-sample estimator. Compare [tile-level ANS](https://arxiv.org/abs/2606.15789).

Three bits per coefficient directly distinguish the four central values or one of four extension classes with 1, 1, 2 and 2 tail bits. Ideal packed cost 3.674. An offline binary solve on 96 tail bits serving 128 values with five-input XORs hit 70.0% of blocks. One flag bit, 20-bit original quantization metadata and raw fallback give only 4.02% mean saving. Feasibility filter only, no independent decoder or physical advantage. Demoted.

## BF16 pilot and decoder contract

[25 fragments](bf16.csv) of 262,144 words each, one central contiguous sample per projection type at five different depths. Qwen 2.5, TinyLlama, SmolLM2, OLMo 2, Falcon3. 12,800 tiles of 512 contiguous BF16 words. These are small adjacent windows. They can hide tails, head-scale drift, extreme values and tensor-layout effects.

Each tile starts at 11 × 64-byte stride. It stores 8 literal bits per word (sign plus 7-bit mantissa), two selector bits per word and a 512-bit side block. The first 32 side bits store four 8-bit pivots, one for each 128-word segment. First pivot 255 marks raw fallback. Keep 8 literal and 2 high exponent bits in place and use a side index in the remaining block to read six additional lines for the six missing exponent bits per word. Cost proxy charges 17 lines on failure. The pilot reconstructs each successful BF16 word from the selectors and solved block. It accounts for fallback arithmetically.

For each 128-word segment with exponent range [lo,hi], try integer pivot b from max(0,hi−7) through min(255,lo+14). Minimize aggregate active tails and prefer the lowest b on ties. With x = exponent − b, assign rank r in the following order.

| x | r | selector | demanded tail bits |
|---|---|---|---|
| 0, 1, 2 | 0, 1, 2 | r | none |
| −1, +3, −2 | 3, 4, 5 | 3 | bits 0,1 of r−3 |
| +4 to +7 | x+2 | 3 | two ones then low four bits of r−6 |
| −3 down to −14 | 7−x | 3 | two ones then low four bits of r−6 |

Tail bit order is little-endian. Each required tail equals the parity of four seed positions in [wire.csv](wire.csv) for the first phase. For coefficient j let lane = j mod 32 and phase = floor(j/32). Replace each listed source p by 32 + ((p−32+30×phase) mod 480). Ignore all unused tails. The encoder solves this sparse binary system exactly, falls back for an out-of-range pivot or inconsistency and also conservatively falls back if more than 488 tail equations are required. Rank alone need not equal equation count. Solve results are rechecked, and all decoded successful words are compared to their source.

The selected first-level network forms six vectors of 32 pairwise seed XORs. For bank indices 0…5 the second stage joins bank pairs (0,1),(2,3),(4,5),(1,2),(3,4),(0,5), with cyclic lane offsets 0,0,0,1,2,4 on the second endpoint. Following a six-edge path changes the lane by −1 mod 32 (or +1 in reverse), giving a 192-cycle. Any proper subset of its edges is a forest, so those incidence rows are independent over the binary field. In this restricted two-stage architecture, full independence of **every proper subset** of n outputs requires at least n intermediate parity nodes, since even-parity rows span at most dimension m−1 on m nodes. This is an elementary graph observation. The workload uses only some masks and it does not require universal independence. The first layer still admits dependencies, so exact offline testing remains necessary.

## Results and interpretation

| Layout | Fraction fitting | Charged bits per weight |
|---|---:|---:|
| Same tree, ideal two-level tightly packed tails | 99.46% | 11.032 |
| Cycle, 384 nominal XOR2 gates for 32 lanes | 99.28% | 11.043 |
| Cycle, second wiring seed | 99.23% | 11.046 |
| Independent four-tap rows, 576 nominal XOR2 | 99.35% | 11.039 |
| Independent three-tap rows, 384 nominal XOR2 | 98.38% | 11.098 |
| Contiguous four-tap rows | 99.09% | 11.055 |
| Contiguous three-tap rows | 96.24% | 11.225 |
| Seven consecutive exponents plus explicit escapes in 12 lines | 100% | 12.000 |

The [ZipServ algorithm](https://arxiv.org/pdf/2603.17435) uses the seven consecutive exponents giving maximum coverage and full BF16 exceptions. An optimistic proxy using one base per matrix fragment needs 11.245 bits of pure payload on average. Local 128-word pivots need 11.240 including bases. [DFloat11](https://arxiv.org/abs/2504.11651) motivates a Huffman control, ideal 10.606 vs empirical entropy 10.563. The [fixed 12-bit comparator](https://github.com/vllm-project/vllm/issues/63626) using 15 consecutive values and raw exponent escapes has optimistic 12.002-bit payload. These ratios omit index and alignment overhead. Archived direct fields zip11 and zipdirect are a vacuous control since reserving 3 bits per weight plus any pivot exceeds 11 lines. The top15 direct fields omit pivot space and are diagnostic only.

Algorithmic overlap is direct. [Genuzio and Vigna §3.1](https://vigna.di.unimi.it/ftp/papers/Compressed.pdf) already constrain only the useful prefix bits of constant-width XOR windows. [CARAMEL](https://arxiv.org/pdf/2305.16545) extends compressed static functions to learned embedding representations. [Kwon et al.](https://openaccess.thecvf.com/content_CVPR_2020/papers/Kwon_Structured_Compression_by_Weight_Encryption_for_Unstructured_Pruning_and_Quantization_CVPR_2020_paper.pdf) model ignored outputs in pruned networks. Any architectural claim must rest on regular shared parity hardware and fixed direct addressing.

No storage lead over tightly packed selectors. The potential advantage is removing two dependent mask rankings and dynamic bit routing. Gate counts exclude input staging or rotation, pipeline registers, wire capacitance, selector logic, exponent reconstruction, spill bandwidth bursts and memory request scheduling. The equal-count independent three-tap alternative is within 0.5% of charged traffic. Assess stronger wiring controls and independent samples before considering a hardware case.

## Held-out challenge and decision

Frozen wiring tested on [30 noncentral windows](held.csv) of SmolLM2-135M, Mistral-7B, Qwen3-14B, OLMo3-32B, Mixtral-8×7B and Qwen2.5-72B. Mixtral includes three different experts. The parent investigator independently reproduced all 55 per-fragment totals and bit-exact round trips, including raw fallbacks. This validates decoding mechanics only. The wider sample has 605 spills out of 15,360 tiles, of which 509 come from one Qwen3-14B down projection. The other slices cannot be counted as independent complete models.

Run `python3 held.py | cmp - held.csv` then `python3 slabs.py | cmp - slabs.csv` for new immutable range samples, and `sh verify.sh` to check controls from the local cache. `python3 access.py`, `python3 orient.py`, `python3 rivals.py` and `python3 rank.py` summarize. The two slab pairs are post-hoc probes, separate from the held-out panel.

- Three or four selector bits identify 7 or 15 consecutive global exponents and one escape. Each 512 coefficients have P bytes of inline literal capacity with one status byte. An overflow uses a four-byte header instead, keeps as many inline literals as fit and charges extra 64-byte lines for the rest. The raw version uses full exponent bytes, the dictionary version fixed-length indices from all observed escape exponents. The small dictionary and base are hot on demand and charged once for storage. The local version has four pivots per tile, uses short offsets spanning all outliers or literal bytes, and moves the entire side record to spill storage on overflow.
- Cold requests uniformly cover aligned nonoverlapping intervals without reuse. BF16 costs 16 transferred bits per coefficient at every tested width. The direct 10-bit interleaved body needs one shared seed line. Packed control stores 8-bit literals separately and reads a prefix of the 2-bit selector plane plus a packed tail line. Literal pools store code and literal planes separately. A local escape triggers reads of earlier selector lines for rank. Contiguous requests share pool lines. The oracle columns waive this rank dependency and interleave the primary literal and code. No cycle, caching, decoding or latency effect is inferred.

| Held-out bits per word | Storage | 128 cold | 256 cold | 512 cold | 4096 cold |
|---|---:|---:|---:|---:|---:|
| Cycle | 11.236 | 16.315 | 12.236 | 11.236 | 11.236 |
| Same tree packed | 11.225 | 18.301 | 13.225 | 11.225 | 11.225 |
| 7 codes, 16B dictionary pool | 11.291 | 20.849 | 15.049 | 12.039 | 11.289 |
| 7 codes, 16B local offset pool | 11.303 | 21.066 | 15.098 | 12.051 | 11.301 |
| 15 codes, 4B raw pool | 12.065 | 12.256 | 12.200 | 12.097 | 12.066 |

- On two disjoint 128 × 17,408 slabs of the anomalous Qwen3 layer 4 projection, row-major costs 16.886 and 16.988. Transposing within 128 output rows, so each pivot serves one input channel, reduces to 11.232 and 11.052. Tightly packed controls achieve 11.113 and 11.032 under the same orientation. A 64-row stripe still exceeds 16. Layers 20 and 35 are stable at both orientations. The exploratory one-bit channel shift uses +3 modulo 256 when the first 16 rows' average exponent is below 119. It reduces first-layer slab costs to 12.177 and 12.199 on the remaining 112 rows before adding 1/112 bit of metadata per word.
- A single-level codebook with two selector bits and fixed 0/0/1/4 suffix lengths achieves 76.1% fit, 84.3% assuming free per-group symbol ranking. Other tested suffix profiles fared worse. This comparison does not exclude adaptive stage depths or a more efficient fallback.
- In the frozen mesh, the shared-pair matrix has rank 192, one phase has rank 191, and from four phases onward combined rank saturates at 479. A three-bank pair-sharing rival plus a direct bit needs only 288 nominal two-input XORs at the same depth and 360 distinct seed inputs, yielding 11.082/11.286 on discovery/held out. Two banks of triple XORs plus one direct bit at depth three use 320 XORs and yield 11.039/11.232. The cycle's first two-input XOR stage cannot be valued solely against an unshared four-input baseline. FPGA four-input lookup tables also undermine a gate-count argument.
- **Demote.** Small cold requests favor the simpler four-bit path. Long requests approach parity with cheap escape pools. Matched bit packing is denser and shares the same layout sensitivity. The measured wire-level advantage is too small to justify a detailed hardware study.
