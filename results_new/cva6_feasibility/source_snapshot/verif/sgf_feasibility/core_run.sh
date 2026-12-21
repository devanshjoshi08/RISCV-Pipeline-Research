#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
here="$repo/verif/sgf_feasibility"
build="$here/build"
images="$build/images"
test=${1:?usage: core_run.sh <taken|not_taken|correct|mispredict|back_to_back|stalled|branch_followed_exception|late_fault> [baseline|candidate]}
variant=${2:-baseline}
case "$variant" in
  baseline) speculative=0 ;;
  candidate) speculative=1 ;;
  *) echo "variant must be baseline (B) or candidate (C)" >&2; exit 2 ;;
esac
mkdir -p "$build/$variant" "$images"
python3 "$here/core_make_images.py" "$images"
# Flist.cva6 is CVA6's audited full-core list.  The wrapper and RVFI converter
# are deliberately appended here; no predictor-only source list is used.
export CVA6_REPO_DIR="$repo"
export HPDCACHE_DIR="$repo/core/cache_subsystem/hpdcache"
export TARGET_CFG=cv64a6_imafdc_sv39
flags="-DSGF_FEASIBILITY -DSGF_SPECULATIVE=$speculative"
hash_file="$build/$variant/core_sources.sha256"
# Hash the pinned revision plus every local RTL/manifest/testbench delta.  This
# deliberately includes more than the obvious predictor files so a metadata
# propagation edit cannot silently reuse an old Verilator binary.
source_hash=$( {
  git -C "$repo" rev-parse HEAD
  git -C "$repo" diff -- Bender.yml Flist.ariane core/Flist.cva6 core
  sha256sum "$repo/core/frontend/gshare_sgf.sv" \
    "$here/core_directed_tb.sv" "$here/core_make_images.py"
  printf '%s' "$flags"
} | sha256sum | awk '{print $1}')
bin="$build/$variant/Vcore_directed_tb"
if [[ ! -x "$bin" || "${REBUILD:-0}" == 1 || ! -f "$hash_file" || "$(<"$hash_file")" != "$source_hash" ]]; then
  verilator --binary --assert --timing -Wno-fatal -j 4 --top-module core_directed_tb \
    -I"$repo/core/include" -I"$repo/corev_apu/tb" \
    -f "$repo/core/Flist.cva6" "$repo/corev_apu/tb/ariane_axi_pkg.sv" \
    "$repo/corev_apu/src/ariane.sv" "$repo/core/cva6_rvfi.sv" "$here/core_directed_tb.sv" \
    --Mdir "$build/$variant" -o Vcore_directed_tb $flags
  printf '%s\n' "$source_hash" > "$hash_file"
fi
delay=0; [[ "$test" == stalled ]] && delay=3
[[ "$test" == late_fault ]] && delay=0
expected=$(awk -v t="$test" '$1==t {print $2}' "$images/core_expected.txt")
args=(+image="$images/core_${test}.hex" +test="$test" +read_delay="$delay")
[[ "$expected" != trap ]] && args+=(+expected="$expected")
"$bin" "${args[@]}" | tee "$build/$variant/core_${test}.log"
