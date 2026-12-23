# Independent validity checks

All measurements here are bounded diagnostics. Use the input checksums to align windows. No ranking, wall-clock speedup or novelty is inferred. Run from this directory on the current host with Python 3.14, clang++, make, zlib and libzstd. Temporary simulator edits are confined to disposable copies.

## Server branch targets

```sh
python3 -B btb_audit.py > check_btb.csv
python3 -B btb_episodes.py > check_episodes.csv
```

`btb_audit.csv` reproduces every existing placement counter, all 14 server streams, both 128 and 512 L1 entries and an 8-way 8192-entry L2 for policies 0–2. Its independent parser uses raw gzip records from [Zenodo](https://zenodo.org/records/13133243), [ChampSim register roles](https://github.com/ChampSim/ChampSim/blob/master/inc/instruction.h) and timestamp LRU. Coverage is a structural upper estimate. Ideal taken-only queries and immediate updates access the correct path. The server trace lacks independent explicit branch types. High-half virtual PC is a kernel proxy. Each row carries full measured instructions and the local address-domain count.

Every candidate comes from a previous L2 hit before moving that entry. The four-entry count searches the same aligned row for up to four earlier queries. A separate eight-entry count searches the previous eight and the next-four count reads unaligned successors. Exact variants require previously stored target, unchanged tag incarnation and no intervening high/low transition or unexplained gap. Lead counts also require the stated number of dynamic instructions of separation. These distances are not cycles. Markov is the previous observed successor of the preceding L1 miss, gated by a current L2 hit. Log8 consults an 8K circular history of preceding miss identities with aligned prediction distances one through eight. Clean log8 additionally checks earlier observed target and continuity within each forecast and prior subsequence. Neither log prices metadata or read bandwidth.

Equal-trace mean events per thousand full measured instructions after 500k warmup, L1 128 and placement 2. User-only and direct-only rows re-run both tiers.

| Stream | L2 hits | Exact row4 | At least 16 instructions | Exact row8 | Exact next4 | Clean log8 |
|---|---:|---:|---:|---:|---:|---:|
| Full | 47.837 | 29.324 | 10.747 | 35.341 | 40.464 | 41.449 |
| Low-half events within full | 10.901 | 5.766 | 3.188 | 7.069 | 8.089 | 7.888 |
| User only | 10.798 | 6.025 | 3.383 | 7.355 | 8.422 | 8.543 |
| Direct only | 30.266 | 18.861 | 10.011 | 22.766 | 26.059 | 26.497 |
| Observed flag and taken | 47.711 | 29.238 | 10.688 | 35.238 | 40.349 | 41.349 |
| Exclude common entry | 29.028 | 16.254 | 6.170 | 19.861 | 22.792 | 23.558 |

The 856-instruction route from 0xffffffff818011b0 through 0xffffffff81800ae7 followed by the same entry occurs 4,782 times touching the measured intervals across Kafka, Tomcat and Finagle HTTP. A separate byte comparison in `btb_episodes.csv` confirms matching PC, branch and register bytes across all occurrences and one full-record SHA-256 per affected trace. Exactly 4,548 occurrences follow the same segment immediately. The repeated path contributes 13.314 hits per thousand full measured instructions. Its cause is unknown. The broader exclusion uses the observed discontinuity-entry PC alone and drops each such interval through its next discontinuity. This sensitivity test is retrospective and data-selected. The contiguous-period diagnostic ignores repetitions across trace discontinuities, which explains its low count here.

## Trace quality

```sh
python3 -B x86_quality.py > check_x86.csv
python3 -B cbp_raw.py > check_cbp.csv
python3 -B champ_audit.py > check_spec17.csv
```

The third script uses pre-existing ephemeral SPEC17 caches, override paths with `--rsd` and `--tc`. All 95 archived 3M windows reproduce all 29,293,385 conditional records exactly, including direction and instruction ordinal. Program-level grouping remains essential. Repeated PCs and string operations materially change memory and opportunity counts. The one-million-record SPEC26 v2 checks use [ChampSim2](https://github.com/rahulbera/ChampSim2/tree/bf574428531848b9c6a7bd27bc05356077f66f5f). No physical address fields are populated. All checked overlap bytes agree with prior visible store data. This verifies virtual-address byte consistency on these windows alone.

`cbp_raw_complete.csv` covers all 52 windows represented in the pinned manifest. An earlier 41-window subset is retained. Across 124.8M architectural instructions, 4,012,606 instructions belong to SIMD-writing PCs with observed variable piece count. In 12,925 loads, division by the dynamic piece count loses byte coverage. In 44,199 multiple-SIMD-output instructions a zero upper word precedes another output, risking incorrect mapping. The two values are diagnostics with different populations.

## CBP build and scheduling

Use [CBP2025](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0), the [PIP archive](https://www.repository.cam.ac.uk/items/7d79733c-6777-423e-8378-cdbc9c1f57ab) and the parent trace cache under `../scratch/traces/cbp`. The local shell variables below name those source inputs. The source utility reads git objects and checks archive hashes. It requires an unused output path. The generated source is ignored by git.

```sh
export CBP_REPO=/tmp/rsd-cbptime.nDB1RNE5/cbp
export PIP_ARCHIVE=/tmp/tc-pip.L2mBmxXZ/cbp2025-pip.tar.xz
python3 -B cbp_sources.py "$CBP_REPO" --pip "$PIP_ARCHIVE"
python3 -B cbp_probe.py > check_timing.csv
python3 -B crack_probe.py --mine-out check_mine.csv > check_cracking.csv
python3 -B history_probe.py > check_history.csv
```

The library patch reconstructs the archived timing logger, B/C operand zero guards and power-of-two scheduler resize. Rebuilt source hashes match the archived engine and PIP source exactly. The 192 KiB TAGE baseline reproduces all six reference conditional, error and charged-cycle totals. Elapsed ROI cycles subtract the first measured fetch and differ by one cycle on web from the prior epoch calculation. Use a common definition.

`cbp_probe_results.csv` shows a 5-op pointer-chasing loop at web PC 0xaaaaab345230. The default 1024-entry window admits 410 outstanding conditionals when that site is fetched. A single-site oracle changes unmodified-schedule 49,249 charged cycles into only 3,090 cycles saved by full replay. With a 256-entry window and no new checkpoint cap the replay loses 139 cycles. The narrower 256-entry runs with 32 and 64 outstanding conditional slots save 1,310 and 2,190 cycles, respectively. The same 32-slot model with perfect data cache loses 254. Callback timing, serialized cache-state mutations, no wrong-path execution and idealized disambiguation preclude direct translation to hardware.

`crack_results.csv` distinguishes native policy 0, a single low lane policy 1, and value-independent two lanes for arithmetic and 16-byte loads per output in policy 2. The [CVP2v2 changelog](https://github.com/eric-rotenberg/CVP/blob/cvp2v2.2/README.md#L22) already identifies the ambiguity of a zero upper lane. Neither policy supplies a faithful execution model for arbitrary vectors. At compress PC 0xffffdfdf08b8, a writer-count feature from the separate branch miner recovers 183 of 192 PIP errors on a late slice. It uses destination metadata unavailable at fetch. The effect disappears with a logical writer count and with both fresh policy controls.

`history_pilot.csv` tests seven separate 4096-entry correction tables on six 2M regions with 400k warmup. Each entry holds a 12-bit tag, validity and 3-bit saturating evidence. Tables train one cycle after execution and remain passive. The 16 most recent fetch piece indicators give 530 net saved mistakes over 36,611 baseline errors. The single compress site contributes 531. Fixed policy 2 loses 54 net over 36,665. The additional 8 KiB is diagnostic. The default IMLI test cannot observe a backward next PC on fallthrough, leaving every measured conditional saturated. A prior-resolved backward hint repairs that reset, leaves 20,906 saturated, and changes 36,665 errors to 36,421, mostly from int. Cycles regress slightly.

## Frozen prefix audit

Obtain the [workshop archives](https://ericrotenberg.wordpress.ncsu.edu/cbp2025-workshop-program/) by the 9 verified public file IDs and SHA-256 in `cbp_archives.csv`. Local copies live under the ignored `.cbp_external` directory. The Cambridge PIP source matches all 17 C++ headers and source files in the workshop PIP archive. The [contest interface](https://ericrotenberg.wordpress.ncsu.edu/cbp2025/) permits immediate correct-path history repair. Use only resolved results to train prediction tables in new probes.

```sh
windows="compress_0_0 compress_2_0 web_2_0 media_1_0 fp_2_0 infra_2_0"
python3 -B prefix_probe.py --profiles piece runlts csc --stock --windows $windows --quota 512 --bins 512 --stride 1 --detail --differences check_diffs.csv > check_sample.csv
python3 -B prefix_probe.py --profiles large pip ball --stock --windows $windows --quota 512 --bins 512 --stride 1 --detail --differences check_controls.csv > check_control.csv
python3 -B feature_probe.py --stock > check_features.csv
python3 -B verify_audit.py
```

Run the commands in bash for word splitting. Stock reverses the archived simulator patch. Each trial changes one dynamic upper SIMD result to an opposite zero status previously seen at the same PC, after reading the value and before calculating the piece count. The trial requires both statuses to have appeared at the same PC. Single SIMD outputs only, with loads restricted to 16 bytes. A copy-on-write replay stops at the first treated execute event or a 96-instruction horizon. The original process is paused during replay. Comparisons end at the earlier cutoff or first direction divergence. Same-schedule matching hashes callback PC, piece, architectural ordinal, stage and time except the treatment's extra piece. It ignores raw sequence numbers and memory widths. Interpret it as a timing control, with the stricter pre-decode checks ruling out later callback effects. The counterfactual is a simulator input perturbation and need not be a real executable program.

`prefix_sample.csv` and `prefix_control.csv` each contain three profiles on six deliberately enriched windows. Per profile, 2,190 interventions cover the first eligible sample per bin with overlapping windows suppressed. PIP, BALL, RUNLTS and CSC changed zero directions in 70,466 same-schedule comparisons. Only PIP and BALL have nonempty fetch callbacks. Neither monitored tracker recorded a changed extra-piece match at a compared branch. RUNLTS had 65 differing available register snapshots, one differing set of selected inputs, and no changed decision. CSC had 349 differing window contexts, 83 while using the correlator. These samples only bound observed direct reliance. They provide no evidence of misuse. The diagnostic 8 KiB piece-history correction changed 15 directions before decode, all on the same schedule. Fixed cracking had zero divergences. The optional first run event listing in `prefix_sample_diffs_partial.csv` omitted initial rows joined to startup logs. The parser now enforces completeness. Use aggregate counters for totals.

A consequential artificial reversal appears in these selected windows. Adding the diagnostic table to TAGE changes 22,036 errors to 20,492 versus PIP 20,628 under native cracking. Fixed cracking changes 22,027 to 21,971 versus PIP 20,702. Added capacity and retrospective selection make this unsuitable as a design ranking. Passive same-schedule results in `feature_stock.csv` separate the signals. Native timing plus data-dependent occupancy saves 1,503 versus 106 with two fixed lanes. Fixed timing plus deliberately restored occupancy saves 1,510 versus 93 with two fixed lanes. Exposing each value only after its first execute reduces the two effects to 112 and 111. A previous completed width hint gives 113 and 102. The main contributions are compress_0_0 and fp_2_0. The adjacent fp_2_1 slice preserves the effect. It is not an independent workload.

The [earlier trace-conversion study](https://webs.um.es/aros/papers/pdfs/jfeliu-iiswc23.pdf) and [wrong-path modeling study](https://webs.um.es/aros/papers/pdfs/cpepi-ispass26.pdf) already motivate validation. The substantive open question is whether stage-by-stage paired perturbations detect and repair material, otherwise hidden experimental reversals across multiple simulator families. An isolated decoder fix and a deliberately vulnerable diagnostic support an engineering correction. A methodology paper needs independent upstream models, fair existing mechanisms affected, validation of legal operand availability, controls for trajectory changes and held-out workload groups.
