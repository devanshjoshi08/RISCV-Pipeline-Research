#!/usr/bin/env python3
"""Generate per-control-event traces from the factorial RTL variants (Verilator).

Reuses the variant/benchmark definitions of results_new/sgf_factorial_study/run_factorial.py
(read-only import) and the passive monitor in this directory.  All build output and traces
go under /tmp/limit_study.  Each run's RESULT line is checked against
results_new/sgf_factorial_ablation.csv so a trace is only accepted if the instrumented
simulation reproduces the published counts exactly.

usage: python3 gen_traces.py [--stages 7] [--variants A B C D] [--jobs 8] [--benchmarks ...]
"""
from __future__ import annotations
import argparse, csv, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True  # do not touch the factorial study's __pycache__
sys.path.insert(0, str(ROOT / "results_new" / "sgf_factorial_study"))
import run_factorial as rf  # noqa: E402  (definitions only; nothing is executed)

WORK = Path("/tmp/limit_study")
RESULT_RE = re.compile(r"RESULT cycles=(\d+) instructions=(\d+) branches=(\d+) mispredictions=(\d+) checksum=([0-9a-fA-F]{8})")
LT_RE = re.compile(r"LT_TOTAL cycles=(\d+) ex2_instructions=(\d+) orphan_shifts=(\d+)")


def build(stage: int, label: str) -> Path:
    v = rf.make_variant(stage, label)
    bdir = WORK / "build" / f"{stage}_{label}"
    bdir.mkdir(parents=True, exist_ok=True)
    exe = bdir / "sim"
    if exe.exists():
        return exe
    defs = [f"-D{d}" for d in v.defines] + [f"-DDUT_MODULE={v.top}"]
    if stage == 6:
        defs.append("-DLT_SIX_STAGE")
    if label == "A":
        defs.append("-DLT_BASELINE")
    cmd = ["verilator", "--binary", "--timing", "--assert", "-Wno-fatal", "-j", "4",
           "--top-module", "limit_trace_tb", f"-I{HERE}", *defs, "--Mdir", str(bdir),
           "-o", "sim", *(str(p) for p in v.sources), str(HERE / "limit_trace_tb.sv")]
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if r.returncode:
        raise SystemExit(f"build failed {stage}{label}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return exe


def reference() -> dict:
    out = {}
    with open(ROOT / "results_new" / "sgf_factorial_ablation.csv") as f:
        for row in csv.DictReader(f):
            out[(row["benchmark"], int(row["stage"]), row["variant"])] = row
    return out


def run(exe: Path, bench, stage: int, label: str, ref: dict) -> str:
    rdir = WORK / "runs" / f"{stage}_{label}" / bench.name
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "program.hex").write_bytes(bench.program.read_bytes())
    tdir = WORK / "traces"
    tdir.mkdir(exist_ok=True)
    trace = tdir / f"{bench.name}_{stage}{label}.txt"
    cmd = [str(exe), "+MAX_CYCLES=50000000", f"+TRACE={trace}"]
    if bench.data is not None:
        cmd.append(f"+DATA_HEX={bench.data.resolve()}")
    r = subprocess.run(cmd, cwd=rdir, text=True, capture_output=True, timeout=3600)
    m = RESULT_RE.search(r.stdout)
    lt = LT_RE.search(r.stdout)
    if r.returncode or not m or not lt:
        return f"FAIL {bench.name} {stage}{label}\n{r.stdout[-2000:]}"
    cyc, ins, br, mis = map(int, m.groups()[:4])
    row = ref[(bench.name, stage, label)]
    ok = (cyc, ins, br, mis) == (int(row["cycles"]), int(row["retired_instructions"]),
                                  int(row["conditional_branches"]), int(row["mispredictions"]))
    meta = WORK / "traces" / f"{bench.name}_{stage}{label}.meta"
    meta.write_text(f"cycles={cyc} minstret={ins} branches={br} mispredictions={mis} "
                    f"checksum={m.group(5)} sim_cycles={lt.group(1)} ex2_instructions={lt.group(2)} "
                    f"orphan_shifts={lt.group(3)} matches_factorial_csv={int(ok)}\n")
    return f"{'OK  ' if ok else 'MISMATCH'} {bench.name} {stage}{label} cyc={cyc} br={br} mis={mis} ex2_instr={lt.group(2)} orphan_shifts={lt.group(3)}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stages", type=int, nargs="+", default=[7])
    ap.add_argument("--variants", nargs="+", default=list("ABCD"))
    ap.add_argument("--benchmarks", nargs="+")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    benches = [b for b in rf.benchmarks() if not a.benchmarks or b.name in a.benchmarks]
    ref = reference()
    exes = {(s, v): build(s, v) for s in a.stages for v in a.variants}
    tasks = [(exes[(s, v)], b, s, v) for s in a.stages for v in a.variants for b in benches]
    with ThreadPoolExecutor(a.jobs) as ex:
        for line in ex.map(lambda t: run(*t, ref), tasks):
            print(line, flush=True)


if __name__ == "__main__":
    main()
