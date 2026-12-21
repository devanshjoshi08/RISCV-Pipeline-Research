#!/bin/bash
# Reuse the native executable's generated Verilator library, relink only the study driver.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "${1:?native build}" && pwd)
out=${2:?new output dir}
mkdir "$out"
cd "$out"
cmp "$here/../../tc/second/core/study.cpp" "$root/sim/study.cpp"
python3 -B - "$root" <<'PY'
import sys,hashlib
from pathlib import Path
root=Path(sys.argv[1])
for k,digest in {'LoadBuffer':'7ac35043aa5f9e26b28d2ca0530f32414edc91f380d7f0d4b3ae97618479d7ff',
 'LoadStoreUnit':'4f45685f3c79ee953ccd2cf174b4843ae298e2e12320a4e021e8e152e9aa3481',
 'BranchSelector':'5ac9db64437604f46af2c96c5138662f0dcbb9eb9dc479f61f9b271051545c1a',
 'Include':'521fa7ffb8fe67cc0070bddd14d191f1edf201933a529359de57ace5c25016f6'}.items():
 assert hashlib.sha256((root/f'src/{k}.sv').read_bytes()).hexdigest()==digest
s=(root/'sim/study.cpp').read_text()
for old,new in [('#include "VTop.h"','#include "VTop.h"\n#include "probe.hpp"'),
    ('cycles<10000000','cycles<30000000'),('cycles++;tick();','''cycles++;
        auto* c=dut->Top->soc->core;
        snapshot(c); unsigned before=memory; tick();
        if(memory!=before)accepted(c,cycles);''')]:
 assert s.count(old)==1
 s=s.replace(old,new)
Path('observe.cpp').write_text(s)
PY
d=$root/obj_dir
v=$(verilator -getenv VERILATOR_ROOT)
flags=()
if [ "$(uname -s)" = Darwin ]; then flags=(-Wl,-U,__Z15vl_time_stamp64v,-U,__Z13sc_time_stampv,-U,_vlog_startup_routines); fi
TMPDIR=$PWD c++ -std=c++17 -Os -I"$here" -I"$d" -I"$v/include" -I"$v/include/vltstd" -DVERILATOR=1 -DVM_COVERAGE=0 -DVM_SC=0 -DVM_TIMING=0 -DVM_TRACE=0 -DVM_TRACE_FST=0 -DVM_TRACE_SAIF=0 -DVM_TRACE_VCD=0 -faligned-new -fbracket-depth=4096 observe.cpp "$d"/{verilated.o,verilated_dpi.o,verilated_threads.o,VTop__ALL.a} -pthread "${flags[@]}" -o observe
