#!/usr/bin/env bash
set -euo pipefail

repo=$(cd "$(dirname "$0")/../.." && pwd)
here="$repo/verif/sgf_feasibility"
workload=${1:?usage: benchmark_run.sh <workload> <baseline|candidate> <image.hex> <expected-hex>}
variant=${2:?usage: benchmark_run.sh <workload> <baseline|candidate> <image.hex> <expected-hex>}
image=${3:?usage: benchmark_run.sh <workload> <baseline|candidate> <image.hex> <expected-hex>}
expected=${4:?usage: benchmark_run.sh <workload> <baseline|candidate> <image.hex> <expected-hex>}

case "$variant" in
  baseline) speculative=0 ;;
  candidate) speculative=1 ;;
  *) echo "variant must be baseline (B) or candidate (C)" >&2; exit 2 ;;
esac

if [[ ! -f "$image" ]]; then
  echo "benchmark image not found: $image" >&2
  exit 2
fi

build="$here/build/performance"
variant_build="$build/$variant"
mkdir -p "$variant_build"

export CVA6_REPO_DIR="$repo"
export HPDCACHE_DIR="$repo/core/cache_subsystem/hpdcache"
export TARGET_CFG=cv64a6_imafdc_sv39
flags="-DSGF_FEASIBILITY -DSGF_SPECULATIVE=$speculative"
if [[ "${CHARACTERIZE:-0}" == 1 ]]; then
  flags="$flags -DSGF_CHARACTERIZATION"
fi
hash_file="$variant_build/sources.sha256"
source_hash=$( {
  git -C "$repo" rev-parse HEAD
  git -C "$repo" diff -- Bender.yml Flist.ariane core/Flist.cva6 core
  sha256sum "$repo/core/frontend/gshare_sgf.sv" "$here/benchmark_perf_tb.sv" \
    "$here/characterization_monitor.svh"
  printf '%s' "$flags"
} | sha256sum | awk '{print $1}')

binary="$variant_build/Vbenchmark_perf_tb"
if [[ ! -x "$binary" || "${REBUILD:-0}" == 1 || ! -f "$hash_file" ||
      "$(<"$hash_file")" != "$source_hash" ]]; then
  verilator --binary --assert --timing -Wno-fatal -j 4 \
    --top-module benchmark_perf_tb \
    -I"$repo/core/include" -I"$repo/corev_apu/tb" -I"$here" \
    -f "$repo/core/Flist.cva6" \
    "$repo/corev_apu/tb/ariane_axi_pkg.sv" \
    "$repo/corev_apu/src/ariane.sv" \
    "$repo/core/cva6_rvfi.sv" \
    "$here/benchmark_perf_tb.sv" \
    --Mdir "$variant_build" -o Vbenchmark_perf_tb $flags
  printf '%s\n' "$source_hash" > "$hash_file"
fi

trace="$variant_build/${workload}.rvfi"
log="$variant_build/${workload}.log"
characterization="$variant_build/${workload}.characterization.csv"
"$binary" \
  +image="$image" \
  +trace="$trace" \
  +characterization="$characterization" \
  +workload="$workload" \
  +variant="$variant" \
  +start_addr="${START_ADDR:-8003f008}" \
  +done_addr="${DONE_ADDR:-8003f000}" \
  +expected="$expected" \
  +max_cycles="${MAX_CYCLES:-100000000}" | tee "$log"
