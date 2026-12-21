# Independent checks of the trace challenges

## Reference predictor

The pinned [CBP reader](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h#L714-L743) initializes the next PC to PC+4, reading an explicit target only if taken. [bp.cc](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/bp.cc#L82-L115) computes taken from the next PC and passes resolved inputs immediately. The [reference predictor](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/cbp2016_tage_sc_l.h) resets IMLIcount only for nextPC < PC and not taken. This is impossible without address wrap. The independent [reader](parse.cc) verified no wrapping PC and consistent conditional directions across 28.8 million records. Its check is deliberately specific to conditional branches. A first draft incorrectly rejected unconditional transfers to PC+4.

The counter reaches 255 by instruction 3,808–35,400 in each of the 12 windows. It stays there throughout **all 2,926,519 measured conditional predictions**. The IMLI-indexed outcome history still shifts, using a constant selector. The stock arm cannot demonstrate performance against a functioning iteration index. Its separate loop predictor is active. Execution-time repair uses a recomputed prediction from saved history and current tables, so the repair condition can differ from the original misprediction. At prediction, the loop decision may still be overridden by the statistical corrector. A counted loop disagreement with TAGE need not change the final prediction.

The [causal sensitivity](../cbp/causal.py) uses an initially empty full-PC set and remembers the last observed taken target orientation. The generated code inserts backward PCs, erases forward PCs on a taken event, and resets on a non-taken event only for a known backward PC. It counts saturation before the update. This matches the independent rule in parse.cc. All taken conditional targets at a given PC were consistent within each window. Measured windows alone yield 307,619 reset events and 75,053 predictions at saturation. Of 1,653,171 measured non-taken events, 554,782 had no observed taken target at that PC yet. This is an extra-state sensitivity using immediate resolved information. It does not reconstruct targets at never-taken sites or model BTB misses and wrong paths.

[windows.csv](windows.csv) splits warm and measured statistics. Its last ten columns count the entire input, exactly like TC instrumentation. The raw word has W=40,K=32,C=167. The seed is the recent history of backward-taken conditional bits. The field counts short-marker changes separately from full unsaturated age changes. Zero reset is already saturated. [cbp.txt](cbp.txt) verifies all 60 archived stock runs, all raw/instrumented epoch vectors and the independent P2 counts. Summing measured epochs includes a zero-instruction drain. Omitting it changes the P2/raw cycle ratio from +0.111741% to +0.111459%, with no window reversing. The average gives both windows of each program equal weight. Do not treat these as 12 independent programs. Raw m=0 logs reused by the P12 scorer were collected with the P2 instrument, so the original raw repetition counter is period-specific.

## Hash and region audit

[projections.py](projections.py) reconstructs the XOR history terms at fixed PC and, for the statistical corrector, fixed intermediate prediction. Both maps are linear over binary inputs. OR inside the compact shift combines disjoint positions. All phase bits and age bits are independent on full codes, so each basis rank gives exact map size and multiplicity. [projections.txt](projections.txt) shows that every change confined to the top byte alters the longest key. At fixed phase, all 128 ages map to different keys. Across phases, the P12 full codes alias 32 to 1, 32 to 1 and 16 to 1 in the longest compact index/tag pair, and 512 to 1 at the longest CBP G table. The short taps can resolve these distinctions jointly in principle. No table sees the joint tuple. At fixed age the compact longest key distinguishes 4,096, 512 and 1,024 phases as capacity increases. A capacity sweep also changes collision behavior.

[regions.py](regions.py) verifies the complete scalar grid and every summary field with rational arithmetic, including signs at zero and program-level removals. It checks the extra 57 compressed prefixes and decoded event file hashes and scans event PCs, directions, ordinals and warm-up counts when passed a working directory. This is a manifest and score audit. It does not independently decompress all x86 inputs or reimplement the trainer. The 95 windows have distinct input and event digests. Only 16 earlier programs contribute the 57 additional windows. Numeric region identifiers do not establish chronology. Loop feedback is immediate even in the 16-instruction-delay arm. The main tables train only events whose ordinal plus delay is strictly below the current ordinal.

[regions.txt](regions.txt) uses candidate minus comparator, with lower better. Removing the two largest program-level improvements separately for each comparison keeps P12 below raw on the new windows in all six settings. At 4,096 bits and immediate feedback the same stress reverses the P12 comparisons with P2 and marker-only. Dropping leela alone reverses the optimistic loop comparison. These deletions describe concentration, without treating a post hoc removal as a new test set.

## Reproduction

Run from this directory with Python 3.10+ and a C++17 compiler. The first three tests use archived aggregate data. The fourth command optionally repeats trace-side validation. The final two commands accept existing run folders or archive filenames under ../cbp and verify the P12 and causal rows when complete. The causal checker expects pre-update counts over the entire window.

```sh
python3 -B projections.py | cmp - projections.txt
python3 -B regions.py /path/to/regions | cmp - regions.txt
python3 -B cbp.py | cmp - cbp.txt
python3 -B windows.py /first/windows /later/windows | cmp - windows.csv
python3 -B cbp.py /path/to/official12
python3 -B cbp.py /path/to/official12 /path/to/causaltest
```

Without trace files, run `python3 -B regions.py` and omit the digest-scan line when comparing. [parse.cc](parse.cc) uses the original CBP record format, independently checks the decompressed record digest in windows.py and never invokes the predictor.
