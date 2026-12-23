# Shared translation interference screen

Do not infer page size, process identity or real page-table latency from these virtual addresses. The inputs are full-system and converted [LLBP server traces](https://zenodo.org/records/13133243). The two files per phase are original counts and signatures of repeat high-half instruction translation misses. Prefixes are SHA-256 checked against ../../inputs/server_prefix.csv and server_long.csv. The short run uses 14 traces, 750,000 instruction warmup and a 2,250,000 instruction interval starting there. The four later intervals use 3M warmup followed by 5M more macros in the corresponding longer files. The measurement ranges do not overlap, although the programs and initial warmup history do. Later samples must not be pooled as independent workloads.

```sh
make
python3 run.py short
python3 run.py long
INSERT=1 python3 run.py short
INSERT=1 python3 run.py long
python3 score.py short long
python3 trade.py short long
```

Separate 64-entry 4-way first-level instruction and data TLBs filter references to a shared 1536-entry 12-way second-level TLB. The base assumption is 4 KiB mappings and modulo VPN indexing. Variants include XOR indexing, 2 MiB text/data/all, 2 MiB high-half mappings and removal of all high-half execution. The software traces carry no ASIDs, invalidation markers, cross-page widths, speculative references or page-table state. An instruction cache diagnostic uses 32 KiB, eight ways and 64-byte virtual lines. Jump means preceding taken flag or PC increment outside 0–15. This is not a misprediction test. [ICARUS](https://www.cse.iitb.ac.in/~biswa/ASPLOS2026.pdf) concerns instruction cache line criticality. The low observed translation counts did not justify a run of that design or a detailed latency model.

[iTP](https://gvavou5.github.io/Documents/Vavouliotis_ASPLOS25.pdf) follows the reported insertion policy with positions numbered 0 (MRU) to 11 (LRU). Instruction insertions and hits use position 4 until an already saturated three-bit counter promotes the entry to 0. Data insertions use 11 and hits use 3. The model keeps type at insertion. The xPTP page-table cache treatment is outside this count study. Strict protection evicts data first and bypasses data if a full set holds only instructions. Mandatory protection excludes bypass. Private and private MIN isolate the two reference types with the entire storage available to each, with MIN also allowed to bypass. The alternatives d0/d4/d8/d10 vary only the iTP data insertion position. Nocode uses LRU only for data in instruction-free sets, and cap2/4/8 protect instruction entries only if the set has at most the given instruction occupancy. All counts are in trace order. The policy comparison is a screening approximation, not a reproduction of the published simulator.

In 31.5M measured macros, low-half execution accounts for 19.72M. iTP leaves 2,123 low-half instruction walks. Of those, 1,451 were first instruction references to the page and 672 were repeat walks (0.0213 per full-trace KI). All 672 missed the proxy instruction cache too. Strict priority saves 657 low and 176 high instruction repeat walks at an additional 374 low and 1,997 high data repeat walks. The 181 high-half instruction repeats include 59 sharing an eight-line PC digest plus virtual page with other programs. They are not independent replications. Using 2 MiB text yields zero repeat low I walks. Enlarging only high-half mappings gives 0.0071 low I repeats/KI. The later intervals give 0.0457 low I repeats/KI at 4 KiB, with 609 of 914 from nodeapp.

Data insertion at position 10 instead of 11 saves 0.1053 repeat data walks/KI but adds 0.0057 instruction walks/KI across all short references. The later figures are 0.2495 saved data and 0.0163 added instruction walks/KI. Protecting up to eight code entries saves both in the later set, but excluding whiskey turns data savings into a 0.0825/KI cost. The alternate insertion script compares weighted counts only. Unknown page mappings and heavy sensitivity to one workload limit the opportunity to justify a new architecture.
