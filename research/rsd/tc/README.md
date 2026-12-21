# Fixed-width history research archive

Start at the [dashboard](DASHBOARD.md), the [SoomRV results](second/results.html), the [RSD results](results.html), [experiment ledger](LOG.md) or [outside review](referee/README.md). This directory holds the research record. There is no journal manuscript here.

The latest [68-program comparison](cross/results.html) links the [research decision and limitations](cross/README.md), [907 archived SoomRV jobs](cross/ledger.csv), [independent algebra](cross/inverse/README.md), [routed timing](cross/layout/README.md) and [reproduction commands](cross/REPRODUCE.md). The parent check also runs `bash cross/check.sh` and rebuilds the new viewer. The earlier viewers describe their original cohorts.

The [second-core report](second/README.md) links the 62-program study, [independent proof](second/independent/TAG_BOUND.md), [exact training census](second/census/README.md) and physical implementation checks. The parent check includes `bash second/check.sh` which also rebuilds the second viewer in scratch.

The [final retention investigation](survival/README.md) adds 60 verified replays. Its [independent model](survival/audit/README.md) checks all outgoing counters. The top-level script includes these checks.

## Recheck without downloads

From this directory, run `bash check.sh` with Python 3.10+ and a C++17 compiler supporting UBSan. This verifies hashes, recomputes paired results, reads the original simulation archives, recounts retirement and update events, runs negative controls and reconstitutes seven physical summaries. The [follow-up](admission/REPRODUCE.md) covers service-side training, [eight more programs](transfer/README.md), the [memory experiments](admission/memory/README.md) and the independent hardware replays. The browser viewer is a self-contained HTML file. Regenerate it with `python3 -B viewer.py >results.html`. Run `bash ../check.sh` separately to verify earlier investigations. To repeat the exhaustive state tests and SAT proofs use `bash theory/run.sh` and `bash run/check12.sh` with Yosys available via PATH or YOSYS. The SAT checks require the supplied width specializations. The controlled error sweep can be rebuilt independently with `bash diagnostic/run.sh /absolute/new/output`.

## Reproduce the primary experiments

Use fresh, absolute output paths without spaces, outside this checkout. Start from the [preparation instructions](../discovery/README.md) through discovery/inputs.sh with the same RV32 GCC, RSD, Verilator, pinned CBP sources, and Unicorn installation. In that setup `$old`, `$extra`, `$extended` and `$unseen` refer to the earlier 26 binaries and `$legacy` to the earlier scratch root containing trace0, exttrace, trace-unseen, cbp, cbp-traces, specbranches, latebranches and spec.json. Use a Python with Unicorn, NumPy and Pillow for UNICORN_PYTHON. The [workload notes](unseen/README.md) document the tool and upstream revisions. The shell and Verilator builds were tested with Apple Clang on a little-endian machine.

```sh
set -euo pipefail
w=$(mktemp -d)
export JOBS=2
fresh="$w/batch"
bash run/build.sh "$w/core"
bash unseen/reproduce.sh "$w/core/Processor" "$fresh" "$w/archives"
"$UNICORN_PYTHON" -B unseen/audit.py "$fresh" --regions "$w/phases"
for g in dev eight new; do
    bash run/grid.sh "$w" "$old" "$extra" "$extended" "$unseen" "$g" "$fresh"
done
bash run/build-rtl.sh "$w/rtl"
bash run/rtl-grid.sh "$w" "$old" "$extra" "$extended" "$unseen" "$fresh"
bash run/extra.sh "$w" "$old" "$extra" "$extended" "$unseen" "$fresh"
for g in dev eight new rtldev rtleight rtlnew extra_dev extra_eight extra_new; do
    cmp "$w/$g/summary.csv" "run/$g.csv"
done
python3 -B audit/verify.py --scratch "$w"
bash shadow/run.sh "$w" "$old" "$extra" "$fresh"
bash shadow/run-targets.sh "$w" "$old" "$extra" "$fresh"
for g in shadow targets; do cmp "$w/$g/summary.csv" "shadow/$g.csv"; done
```

`--scratch` permits incomplete runs, hence the preceding nine byte comparisons. The normal offline verifier requires every row. The [observer study](shadow/README.md) has two extra simulated tables per paired comparison across the two leader runs. Do not charge passive instrumentation as an evaluated design.

## Trace and controlled experiments

```sh
bash screen/run.sh "$w/screen" "$legacy"
python3 -B regions/fetch.py "$w/regions" "$legacy/spec.json"
python3 -B regions/run.py "$w/regions/run" "$w/regions/branches" "$legacy/specbranches" "$legacy/latebranches"
for f in earliest middle latest; do cmp "$w/regions/run/$f.csv" "regions/$f.csv"; done
bash rotation/run.sh "$w/rotate" "$legacy" "$w/regions/branches"
for m in parity rewire wire6 mix5; do
    bash parity/run.sh "$w/$m" "$legacy" "$w/regions/branches" "$w/rotate" "$m"
done
python3 -B natural/run.py "$legacy" "$w/rotate" "$w/regions/branches" "$w/natural"
python3 -B in_core/prepare.py "$w/controlled2"
python3 -B referee/calibration.py "$w/controlled2"
python3 -B run/execute.py "$w/core" "$w/patterns" "$old" "$extra" "$w/controlled2" --cohort extra --grid ct30,ct31,ct38,ct39,cl30 --jobs "$JOBS"
python3 -B run/execute.py "$w/rtl" "$w/rtl_patterns" "$old" "$extra" "$w/controlled2" --cohort extra --grid ct30,ct38 --jobs "$JOBS"
bash parity/core.sh "$w" "$old" "$extra" "$unseen" "$fresh" "$extended"
for g in patterns rtl_patterns; do cmp "$w/$g/summary.csv" "in_core/$g.csv"; done
for g in wire_dev wire_eight wire_new wire_patterns; do cmp "$w/$g/summary.csv" "parity/$g.csv"; done
```

The [rotation decoder](rotation/decode.py) consumes the archived raw RTL data after checking it against independently derived PC/outcome hashes. It uses conditional ordinals only at zero delay. Downloaded input data stays outside the repository. For archival maintenance only, use package.py and optional source arguments to the scorers in a disposable copy. These can create or replace compressed evidence. The check script takes no write-back path.

## Reference predictor and hardware

Recreate `$first` and `$later` as the windows directories in the [first](../cbp-time/README.md) and [later](../cbp-later/README.md) CBP procedures. Each contains six .gz files. The CBP source directory must contain commit 607496629452740887dc1b90a46834cc90dda1e0.

```sh
bash cbp/build.sh "$legacy/cbp" "$w/stock"
python3 -B cbp/run.py "$w/stock" "$w/official" "$first" "$later"
python3 -B cbp/extend.py "$w/stock" "$w/extended" "$w/official12" "$first" "$later"
python3 -B cbp/causal.py "$w/extended" "$w/causal12" "$w/reset12" "$first" "$later"
python3 -B review/cbp.py "$w/official12" "$w/reset12" | cmp - review/final.txt
```

The last check uses the archived stock baseline. See [physical reproduction](physical/REPRODUCE.md) for the mapped table, library digests, tool versions, routed timing scripts and failure logs. For the smaller union cost test, set YOSYS to the pinned executable, then run `python3 -B union/measure.py "$full" "$w/union"` on the earlier [synthesis build](../synthesis/rebuild.sh) full directory. Compare whole.csv, whole_paths.csv and upsized.csv against [union](union/). The full family has no physical timing result.

The [original protocols](PLAN.md) distinguish exploratory comparisons from the frozen selection. Research code, scripts, analysis and notes used Codex assistance. Peer review by a separate human researcher and author verification remain essential for any eventual submission. The independent checks in this repository are separate computational implementations and delegated technical critiques.
