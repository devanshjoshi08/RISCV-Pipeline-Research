# Late branch resolution and predictor implementation

[Dashboard](DASHBOARD.md) · [Experiment log](LOG.md) · [Earlier search](../horizon/DASHBOARD.md) · [Closed encoding study](../tc/DASHBOARD.md)

The unit of comparison here is a **window**. Six categories have an early and later exposed window (a, b) and a [different archive member](inputs/README.md) (c). Each contains 2.4 million architectural instructions. The first 400,000 warm predictor and machine state. Measurements include the final drain. The aggregate is 24 million scored instructions for the pilot and 12 million for the reserved members per configuration. These are deliberately selected contest traces. Media has extensive code overlap. The first plans withheld c from initial development, and the subsequent screens reuse it. Do not treat c as a permanently blind test or as six independent programs.

The [pinned CBP source](https://github.com/ramisheikh/cbp2025/tree/607496629452740887dc1b90a46834cc90dda1e0) uses a correct-path simulation with modeled out-of-order execution and perfect indirect prediction. These results do not measure a RISC-V implementation. [RV arithmetic](rv/README.md) and [masked operands](mask/README.md) separately use passive SoomRV observations on 68 previously exposed RV32 programs. The experiments share no assumption that a simulated tick has one physical clock period.

## Offline checks

From this directory run `bash check.sh` with Python 3.12 or later. The scripts verify the earlier manifests, hashes in this snapshot, archived events, counters, decisions, independent audits and comparison tables. They need neither traces nor network access. Keep assertions enabled. Offline tests cannot reconstruct a raw trace or authenticate simulator behavior absent the raw inputs.

Each of [pilot](pilot/runs.csv), [reserved](reserved/runs.csv), [pilot2](pilot2/runs.csv) and [reserved2](reserved2/runs.csv) has a compressed JSON mapping keyed by window. Version 2 applies [calendar repair](scheduler/README.md) and the register-guard sensitivity. The first two capture the native reference. `log` is the full simulator log and `sha` pins the full timing stream. `rf`, `events`, `loads`, `path` and `token` contain integer rows emitted respectively by [register audit](frontier/rf.cc), [frontier](frontier/README.md), [load observations](loads/README.md), [single and joint interventions](leverage/README.md) and [transfer](credit/README.md). `measured` gives conditional counts, errors and charged wrong-path ticks from the timing records. [verify.py](verify.py) joins the rows by dynamic piece and reconciles them with epochs. Use it without `--write` for comparison, including with a fresh execution directory as second argument. Do not replace archived evidence during replication.

## Fresh simulator run

Use a disposable copy with a C++17 compiler, make, git and zlib. Point `cbp` at a clone with the pinned revision, `win` and `later` at the [early](../cbp-time/README.md) and [later](../cbp-later/README.md) gzip windows, and `unseen` at the [second members](inputs/README.md). The runner checks uncompressed SHA-256 values before launching. Allow about 45 GiB free for all builds, timing files, callback logs and the modern study. Adjust parallelism to the machine. All output directories must be new.

```sh
set -eu
q=$(mktemp -d)
export JOBS=4
python3 -B frontier/build.py "$cbp" "$q/native"
python3 -B frontier/build.py "$cbp" "$q/fixed" strict
python3 -B scheduler/rebuild.py "$q/fixed" "$q/calendar"
for suffix in '' 2; do
  variant=native
  if [ -n "$suffix" ]; then variant=calendar; fi
  python3 -B frontier/run.py "$q/$variant" "$q/pilot$suffix" "$win" "$later"
  python3 -B frontier/run.py "$q/$variant" "$q/reserved$suffix" "$unseen"
  for split in pilot reserved; do
    python3 -B verify.py "$split$suffix" "$q/$split$suffix"
  done
done
python3 -B ports/build.py "$q/calendar" "$q/observer"
python3 -B frontier/run.py "$q/observer" "$q/portsA" "$win" "$later"
python3 -B frontier/run.py "$q/observer" "$q/portsB" "$unseen"
for script in scheduler launch waiting ports; do
  python3 -B "$script/check.py" --write "$q"
done
python3 -B ports/audit/verify.py "$q"
```

Compare the regenerated evidence in the disposable copy against its original manifest. The [port audit](ports/audit/README.md), [request audit](address_audit/README.md), [transfer decomposition](transfer/README.md), [calendar intervention](equal/README.md), [modern baseline instructions](modern/README.md) and [independent timing replay](audit/README.md) describe their additional inputs. The original simulator, published predictor and workload bytes remain outside this archive. The native and corrected schedules are alternative measurements of the same observations. Never pool them as additional samples.
