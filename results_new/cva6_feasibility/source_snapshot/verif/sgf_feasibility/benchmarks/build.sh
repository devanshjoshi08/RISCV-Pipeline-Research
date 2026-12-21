#!/usr/bin/env bash
set -euo pipefail

bench_dir=$(cd "$(dirname "$0")" && pwd)
out_dir=${1:-"$bench_dir/../build/images"}
cc=${CC:-riscv64-elf-gcc}
objcopy=${OBJCOPY:-riscv64-elf-objcopy}
objdump=${OBJDUMP:-riscv64-elf-objdump}
size_tool=${SIZE:-riscv64-elf-size}

mkdir -p "$out_dir"

common_cflags=(
  -O1 -march=rv64imac_zicsr -mabi=lp64 -mcmodel=medany -mno-relax
  -ffreestanding -fno-builtin -fno-common -fdata-sections -ffunction-sections
  -nostdlib -nostartfiles -static
  -I"$bench_dir/include" -I"$bench_dir"
)
ldflags=(
  -T "$bench_dir/link.ld"
  -Wl,--gc-sections,--build-id=none,--no-relax
)

emit_image() {
  local name=$1
  shift
  local elf="$out_dir/bench_${name}.elf"
  local binary="$out_dir/bench_${name}.bin"
  "$cc" "${active_cflags[@]}" "${ldflags[@]}" -o "$elf" \
    "$bench_dir/start.S" "$bench_dir/runtime.c" "$@" -lgcc
  "$objcopy" -O binary "$elf" "$binary"
  od -An -v -t x1 "$binary" | tr -s ' ' '\n' | sed '/^$/d' \
    > "$out_dir/bench_${name}.hex"
  "$objdump" -d "$elf" > "$out_dir/bench_${name}.dump"
  "$size_tool" "$elf"
}

active_cflags=( "${common_cflags[@]}" )
emit_image branch_heavy "$bench_dir/branch_heavy.c"

coremark_sources=(
  "$bench_dir/coremark/core_portme.c"
  "$bench_dir/coremark/core_list_join.c"
  "$bench_dir/coremark/core_main.c"
  "$bench_dir/coremark/core_matrix.c"
  "$bench_dir/coremark/core_state.c"
  "$bench_dir/coremark/core_util.c"
)
active_cflags=( "${common_cflags[@]}" -I"$bench_dir/coremark" )
emit_image coremark "${coremark_sources[@]}"

active_cflags=(
  "${common_cflags[@]}"
  -I"$bench_dir/embench"
  -DGLOBAL_SCALE_FACTOR=1 -DWARMUP_HEAT=1
)
embench_common=(
  "$bench_dir/embench/main.c"
  "$bench_dir/embench/beebsc.c"
)
emit_image huffbench "${embench_common[@]}" "$bench_dir/embench/huffbench.c"
emit_image crc32 "${embench_common[@]}" "$bench_dir/embench/crc32.c"
emit_image aha-mont64 "${embench_common[@]}" "$bench_dir/embench/aha-mont64.c"
emit_image edn "${embench_common[@]}" "$bench_dir/embench/edn.c"
emit_image matmult-int "${embench_common[@]}" "$bench_dir/embench/matmult-int.c"
emit_image nettle-aes "${embench_common[@]}" "$bench_dir/embench/nettle-aes.c"
emit_image sglib-combined "${embench_common[@]}" "$bench_dir/embench/sglib-combined.c"
emit_image statemate "${embench_common[@]}" "$bench_dir/embench/statemate.c"

{
  printf 'compiler=%s\n' "$("$cc" -dumpfullversion)"
  printf 'binutils=%s\n' "$("$objcopy" --version | sed -n '1s/^.* //p')"
  printf 'common_cflags='
  printf '%q ' "${common_cflags[@]}"
  printf '\n'
  printf 'coremark_revision=1f483d5b8316753a742cbf5590caf5bd0a4e4777\n'
  printf 'embench_revision=09c2ed8c3b7008c95d08b038de4a3f6dc103ed70\n'
  printf 'workloads=branch_heavy coremark aha-mont64 crc32 edn huffbench matmult-int nettle-aes sglib-combined statemate\n'
  printf 'branch_heavy_source=programs/c/bench_branch_heavy.c\n'
} > "$out_dir/benchmark_build_metadata.txt"

{
  printf 'branch_heavy 0000000000000361\n'
  printf 'coremark e7141fd78e3afcaf\n'
  printf 'huffbench 0000000100000000\n'
  printf 'crc32 0000000100002ca9\n'
  printf 'aha-mont64 0000000100000000\n'
  printf 'edn 0000000100000000\n'
  printf 'matmult-int 0000000100000000\n'
  printf 'nettle-aes 0000000100000000\n'
  printf 'sglib-combined 0000000100003aca\n'
  printf 'statemate 0000000100000000\n'
} > "$out_dir/benchmark_expected.txt"

shasum -a 256 "$out_dir"/bench_*.elf "$out_dir"/bench_*.hex \
  > "$out_dir/benchmark_images.sha256"
