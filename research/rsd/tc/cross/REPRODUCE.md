# Rebuild the cross-address study

From `research/rsd/tc/cross` run `bash check.sh` for all offline checks, or `bash ../check.sh` for the entire research archive. Use Python with assertions enabled, a C++17 compiler, bash and standard command-line utilities. The data include per-job stdout, compressed passive logs and the routed netlists, timing reports and SAT logs. The clean-export check reads the archived artifacts. It does not rerun simulations, placement or SAT.

## Fresh model builds

Follow the [SoomRV build notes](../second/core/README.md) including its Verilator version. Paths below must be absolute. Use new scratch directories on a little-endian host. Set BATCH, NINE, FINAL and APPS to the rebuilt batch directories for [45](../second/inputs/README.md), [nine](../second/newapps/README.md), [eight](../second/finalapps/README.md) and [six](apps/README.md) applications. Keep the archived controls available during scoring. Unset RAW_ONLY and EXTRA_PATCH. The [driver](run.py) verifies ROM, hex and trace digests before starting. Each program and mode has a separate simulator process. The experiments assume no CPU frequency scaling of the simulated clock. Wall-clock host run times are irrelevant.

```bash
set -euo pipefail
export JOBS=4
X=$(mktemp -d)
PACK="$X/packed"
mkdir -p "$PACK"/{probe,first,window,guard,route}
function build_cross_model {
    EXTRA_PATCH="$PWD/$1/patch.py" bash ../second/core/build.sh "$X/$2"
}
function run_old_cohorts {
    mkdir "$X/$2"
    for g in old45 new9 eight; do
        case "$g" in
            old45) data=$BATCH;;
            new9) data=$NINE;;
            eight) data=$FINAL;;
        esac
        python3 -B run.py "$X/$1" "$data" "$X/$2/$g" probe/modes.json "$g" --jobs "$JOBS" > "$X/$2/$g.log"
    done
}

build_cross_model probe p3
run_old_cohorts p3 tickets
python3 -B probe/pack.py "$X/tickets" "$PACK/probe" > "$PACK/digests.csv"
cmp probe/digests.csv "$PACK/digests.csv"
for f in "$PACK"/probe/*.xz;do cmp "$f" "probe/logs/$(basename "$f")";done

build_cross_model guard guard
run_old_cohorts guard guards
for g in old45 new9 eight;do
    python3 -B measure.py guard pack "$g" "$X/guards" "$PACK/guard"
done
build_cross_model first one
python3 -B first/run.py "$X/one" "$X/jobs" "$BATCH" "$NINE" "$FINAL"
python3 -B first/analyze.py pack "$X/jobs" "$PACK/first/first.tar.xz"
bash first/replay.sh "$X/tracked" "$FINAL" "$X/ri"
python3 -B first/analyze.py pack "$X/ri" "$PACK/first/replay.tar.xz"

bash window/build.sh "$X/window"
bash window/test.sh "$X/extension" "$X/window" "$BATCH" "$NINE" "$FINAL" "$APPS"
for g in long native ordinary old45 new9 eight;do
    python3 -B measure.py window pack "$g" "$X/extension" "$PACK/window"
done
build_cross_model votes served
mkdir "$PACK/votes"
python3 -B run.py "$X/served" "$APPS" "$X/votes" votes/modes.json long --jobs "$JOBS"
python3 -B votes/read.py pack "$X/votes" "$PACK/votes/served.tar.xz"

build_cross_model route route
bash route/test.sh "$X/routed" "$X/route" "$BATCH" "$NINE" "$FINAL" "$APPS"
python3 -B route/read.py pack "$X/routed" "$PACK/route"
python3 -B inverse/rtl.py "$X/route"
for f in "$PACK"/*/*.tar.xz;do cmp "$f" "$(basename "$(dirname "$f")")/$(basename "$f")";done
```

The first capture supplied the earlier pilot directory as an extra `probe/pack.py` argument. In a new run without it, stripping the discrepancy records must match the original pilot hash in the frozen digest file. The route anchors and all logs are compared to frozen data. Compressor or tar version differences can affect the outer bytes. Compare uncompressed members by name if needed.

## Independent checks

- For retirement phases see [independent execution](external/README.md), where W is the just-built `$X/window` and A is the application build containing APPS. Set R to a fresh scratch path.
- The [provider unit test](audit/README.md), [counter bound](bound/README.md), [period witnesses](cycles/README.md), [RTL masking experiment](maskcheck/README.md), [first-event checks](review/README.md), [inverse checks](inverse/README.md) and [omission checks](robust/README.md) have independent entry points.
- For ASIC work use the [original three designs](layout/README.md) and [tag-only extension](wires/README.md) with their checked model and tool versions. The exact router and technology inputs matter. The cell libraries are educational. No foundry or whole-core claims follow.
