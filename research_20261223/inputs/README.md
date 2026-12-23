# Trace inventory and replay

The files here contain metadata and extraction code. Raw inputs remain local, excluded by the research directory's gitignore. Sizes and hashes identify **prefixes**. They do not constitute full-archive checksums. Prefixes of compressed streams can end mid-record. Decode only complete records, declare an evaluation interval and stop on insufficient input. Record hashes are the cross-platform identity for repacked gzip members.

## Data origin

- [Jain and Sheikh, CBP2025 Full Traces](https://zenodo.org/records/15883615), CC BY 4.0. Three distinct member names per category, up to three adjacent 2.4M-instruction windows each. This is a convenience sample of six categories. No assumption of 52 independent applications. Input layout is defined by [the competition reader](https://github.com/ramisheikh/cbp2025/blob/607496629452740887dc1b90a46834cc90dda1e0/lib/trace_reader.h). The local counter operates on architectural records prior to SIMD or store splitting. Repacked names are group_member_window.gz. Old A, B and C correspond to 0_0, 0_1 and 1_0, respectively. All 18 old raw hashes matched. Original compressed ranges are read-only.
- [SPEC CPU2017 ChampSim archive](https://zenodo.org/records/10960004). Three subsets (20, 18, 57) give 95 unique regions of 20 programs. Each 6 MiB compressed XZ prefix supplies at least 3M 64-byte records. Cluster inference at program level. Exact raw and branch checks are in ../audit/champ_checks.csv.
- [ChampSim2 SPEC CPU2026](https://github.com/rahulbera/ChampSim2) [format at bf574428](https://github.com/rahulbera/ChampSim2/blob/bf574428531848b9c6a7bd27bc05356077f66f5f/inc/trace_instruction.h). First 16 MiB compressed data from the largest-weight SimPoint of each program, plus the second largest where available. Weights and interval numbers are in the manifest. A short prefix is not a full SimPoint. Second intervals are transfer tests within a program. The v2 format has 512-byte records. The PA fields are unpopulated on inspected samples. The largest GCC and LLVM intervals have longer prefixes for time splits.
- [Schall et al., Server Traces for The Last-Level Branch Predictor](https://zenodo.org/records/13133243), 14 distinct named sources excluding the small Node duplicate. Four selected extensions overlap the original prefixes. Early full-system paths can repeat across programs. Charlie, Delta, Merced and Whiskey use Google sources. See the original notice and license at the link. 
- [DPC4 workload archive](https://github.com/CMU-SAFARI/DPC4), 12 GTrace variants and 23 Graph file prefixes selected by family and lexical filename, per get_dpc4.py. Input group names do not imply 12 independent applications or unique graphs. Google workloads can overlap LLBP in origin. Ligra uses XZ and the other selected Graph traces use gzip.

## Rebuild

Run in research_20261223. The code uses Python 3.15, curl and C++20 on Apple Silicon. Extraction of zstd with compression.zstd requires Python 3.14 or later. The downloaders check sizes and HTTP ranges. Rerun only missing sets. To refresh a manifest redirect into a new path, check it and compare before replacing the old one. A clean replay downloads several GB. To verify the current local copy without requesting anything, run the last line alone.

```
python3 -B inputs/get_cbp.py --manifest inputs/cbp_ranges.csv
python3 -B inputs/cbp_extract.py
python3 -B inputs/get_spec17.py
python3 -B inputs/get_server.py
python3 -B inputs/get_spec26.py
python3 -B inputs/get_spec26.py --rank 1 --out scratch/traces/spec26_phase2
python3 -B inputs/get_dpc4.py
python3 -B inputs/get_dpc4.py --set Graph
python3 -B inputs/longer.py spec26 'gcc|llvm' 96
python3 -B inputs/longer.py server '^whiskey$|^dacapo-spring$|^benchbase-wikipedia$|^nodeapp-nodeapp$' 48
python3 -B inputs/verify.py
```

No git operation or access to a previous research tree is required for these inputs. Some early pilot scripts in individual lanes also use cached legacy simulator binaries or derived schedules. Consult the lane's notes and prefer the independent rebuilds for claims.

## Additional reserved CBP25 members

The extended input has 20 further windows (48M macros) from 10 later compressed members of four categories. Reserved for prospective screens as of 08:18 UTC. This is a *member* partition, with no claim of distinct applications or phases. All 24 overlapping earlier record hashes matched. The extended range list includes all original ranges. The extended window manifest omits the earlier members. Run the last command alone for offline integrity checks.

```
python3 -B inputs/get_cbp.py --manifest inputs/cbp_extra_ranges.csv >scratch/recovered-ranges.csv
python3 -B inputs/cbp_extract.py --manifest scratch/recovered-ranges.csv --dest scratch/traces/cbp_extra --groups int web compress infra --chunks 2 >scratch/recovered-windows.csv
python3 -B inputs/extras.py
```

## Later Google trace members

The eligibility experiment additionally uses the [last lexicographic member](gtrace_last.csv) per Google family. This panel is disjoint by trace filename from the initial Google windows. It is within-family transfer. The 24 MiB gzip prefixes are intentionally incomplete. The [reader](../frontend/extract.py) retained up to 6M complete macros after allowing for the next instruction. Three Sierra variants are shorter. The two independent control-stream readers agree on lengths.

```sh
python3 -B inputs/get_dpc4.py --set gtrace_v2 --mib 24 --index -1 --out scratch/traces/gtrace_last >scratch/gtrace_last.csv
cmp scratch/gtrace_last.csv inputs/gtrace_last.csv
python3 -B frontend/extract.py gtrace_last --limit 6000000 >scratch/gtrace_last_census.csv
cmp scratch/gtrace_last_census.csv frontend/gtrace_last_census.csv
```
