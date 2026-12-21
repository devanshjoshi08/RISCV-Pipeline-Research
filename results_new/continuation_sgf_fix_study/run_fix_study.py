#!/usr/bin/env python3
"""SGF-fix continuation study: build, run, validate.

Builds (Verilator, one per stage and kind) under $SGF_FIX_WORK (default
/tmp/sgf_fix_study). Canonical arms (A/B/D) are built from copies of the exact
sources the factorial study used (copied into src/canonical/ and hash-checked
against the repo); every other arm uses src/branch_predictor_fix.sv inside the
generated src/*_fix_top.sv with run-time plusargs.

Writes results.csv (one row per benchmark x stage x arm) next to this file.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = HERE / "src"
CANON = SRC / "canonical"
WORK = Path(os.environ.get("SGF_FIX_WORK", "/tmp/sgf_fix_study"))
RESULT_RE = re.compile(r"RESULT cycles=(\d+) instructions=(\d+) branches=(\d+) "
                       r"mispredictions=(\d+) checksum=([0-9a-fA-F]{8})")
STAT_RE = re.compile(r"FIXSTAT cond_updates=(\d+) ckpt_eq_committed=(\d+) spec_shifts=(\d+)")

SHARED = ["pkg_riscv.sv", "alu.sv", "mdu.sv", "control.sv", "branch_unit.sv",
          "csr_unit.sv", "regfile.sv", "imm_gen.sv", "pc.sv", "icache.sv",
          "imem.sv", "dmem.sv", "pipe_if_id.sv", "pipe_id_ex.sv",
          "pipe_ex_mem.sv", "pipe_mem_wb.sv", "pipe_ex1_ex2.sv"]
STAGE_FILES = {
    6: [("rtl", "forwarding_unit.sv"), ("rtl", "hazard_unit.sv")],
    7: [("rtl_7stage", "forwarding_unit.sv"), ("rtl_7stage", "hazard_unit.sv"),
        ("rtl_7stage", "pipe_if1_if2.sv")],
    8: [("rtl_8stage", "forwarding_unit.sv"), ("rtl_8stage", "hazard_unit.sv"),
        ("rtl_8stage", "pipe_if1_if2.sv"), ("rtl_8stage", "pipe_mem1_mem2.sv")],
}
TOPS = {6: ("rtl", "rv32i_pipeline"), 7: ("rtl_7stage", "rv32i_pipeline_7stage"),
        8: ("rtl_8stage", "rv32i_pipeline_8stage")}

# Copied verbatim from results_new/sgf_factorial_study/run_factorial.py:benchmarks().
BENCHMARKS = [
    ("bench_branch_heavy", "programs/asm/bench_branch_heavy.hex", None),
    ("coremark", "programs/asm/coremark_official.hex", "programs/coremark/data.hex"),
    ("aha-mont64", "programs/asm/embench_aha-mont64.hex", "programs/asm/embench_aha-mont64_data.hex"),
    ("crc32", "programs/asm/embench_crc32.hex", "programs/asm/embench_crc32_data.hex"),
    ("edn", "programs/asm/embench_edn.hex", "programs/asm/embench_edn_data.hex"),
    ("huffbench", "programs/asm/embench_huffbench.hex", "programs/asm/embench_huffbench_data.hex"),
    ("sglib-combined", "programs/asm/embench_sglib-combined.hex", "programs/asm/embench_sglib-combined_data.hex"),
    ("statemate", "programs/asm/embench_statemate.hex", "programs/asm/embench_statemate_data.hex"),
    ("matmult-int", "programs/embench/matmult-int.hex", None),
    ("nettle-aes", "programs/embench/nettle-aes.hex", "programs/embench/nettle-aes_data.hex"),
]

# arm -> (build kind, plusargs)
def fix(spec, ckpt, gate, evset, hist=6):
    return ("fix", {"SPEC": spec, "CKPT": ckpt, "GATE": gate, "EVSET": evset, "HIST": hist})

ARMS = {
    "A": ("A", {}), "B": ("B", {}), "D": ("D", {}),                   # canonical builds
    "A_new": fix(0, 0, 0, 0), "B_new": fix(0, 1, 0, 0), "D_new": fix(1, 1, 0, 0),  # reproductions
    "D_gate": fix(1, 1, 1, 0),                                        # stall/squash gating only
    "D_ev1": fix(1, 1, 0, 1), "D_ev2": fix(1, 1, 0, 2),               # event set only
    "D_fix1": fix(1, 1, 1, 1), "D_fix2": fix(1, 1, 1, 2),             # both fixes
    "B_ev1": fix(0, 1, 0, 1),                                         # resolved arm, cond-only history
}
for h in (2, 4, 5):
    ARMS[f"A_h{h}"] = fix(0, 0, 0, 0, h)
    ARMS[f"B_h{h}"] = fix(0, 1, 0, 0, h)
    ARMS[f"B_ev1_h{h}"] = fix(0, 1, 0, 1, h)
    ARMS[f"D_h{h}"] = fix(1, 1, 0, 0, h)
    ARMS[f"D_fix1_h{h}"] = fix(1, 1, 1, 1, h)
    ARMS[f"D_fix2_h{h}"] = fix(1, 1, 1, 2, h)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_canonical() -> None:
    """Copy the canonical sources into src/canonical (or verify existing copies)."""
    pairs = [(ROOT / "rtl" / n, CANON / "rtl" / n) for n in SHARED]
    pairs += [(ROOT / d / n, CANON / d / n) for files in STAGE_FILES.values() for d, n in files]
    for stage, (d, base) in TOPS.items():
        for suffix in ("", "_sgf"):
            pairs.append((ROOT / d / f"{base}{suffix}_top.sv", CANON / d / f"{base}{suffix}_top.sv"))
    pairs += [(ROOT / "rtl" / "branch_predictor.sv", CANON / "rtl" / "branch_predictor.sv"),
              (ROOT / "rtl" / "branch_predictor_sgf.sv", CANON / "rtl" / "branch_predictor_sgf.sv"),
              (ROOT / "results_new/sgf_factorial_study/branch_predictor_factorial.sv",
               CANON / "branch_predictor_factorial.sv"),
              (ROOT / "tb" / "sgf_evaluation_tb.sv", CANON / "tb" / "sgf_evaluation_tb.sv")]
    for src, dst in pairs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copy2(src, dst)
        if sha(src) != sha(dst):
            raise SystemExit(f"canonical copy differs from repo: {src}")


def sources(stage: int, kind: str) -> tuple[str, list[Path]]:
    d, base = TOPS[stage]
    files = [CANON / "rtl" / n for n in SHARED]
    files += [CANON / dd / n for dd, n in STAGE_FILES[stage]]
    if kind == "A":
        top = f"{base}_top"
        files += [CANON / "rtl" / "branch_predictor.sv", CANON / d / f"{top}.sv"]
    elif kind == "D":
        top = f"{base}_sgf_top"
        files += [CANON / "rtl" / "branch_predictor_sgf.sv", CANON / d / f"{top}.sv"]
    elif kind.startswith("B"):
        top = f"{base}_sgf_top"
        files += [CANON / "branch_predictor_factorial.sv", CANON / d / f"{top}.sv"]
    else:
        top = f"{base}_fix_top"
        files += [SRC / "branch_predictor_fix.sv", SRC / f"{top}.sv"]
    return top, files + [CANON / "tb" / "sgf_evaluation_tb.sv"]


def build(stage: int, kind: str) -> Path:
    top, files = sources(stage, kind)
    mdir = WORK / "build" / f"{stage}_{kind}"
    mdir.mkdir(parents=True, exist_ok=True)
    defines = []
    if kind == "B":
        defines = ["-DFACTOR_SPECULATIVE_HISTORY=0", "-DFACTOR_CHECKPOINT_TRAINING=1"]
    if kind == "D":
        defines = ["-DSGF_CONF_FILTER=0"]
    cmd = ["verilator", "--binary", "--timing", "--assert", "-Wno-fatal", "-j", "2",
           "--top-module", "sgf_evaluation_tb", f"-DDUT_MODULE={top}", *defines,
           "--Mdir", str(mdir), "-o", "sim", *map(str, files)]
    out = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    (mdir / "build.log").write_text(out.stdout + out.stderr)
    if out.returncode:
        raise SystemExit(f"build failed {stage} {kind}: see {mdir/'build.log'}")
    return mdir / "sim"


def run(stage: int, arm: str, bench: tuple, exe: Path) -> dict:
    name, prog, data = bench
    kind, args = ARMS[arm]
    rdir = WORK / "runs" / f"{name}_{stage}_{arm}"
    rdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / prog, rdir / "program.hex")
    cmd = [str(exe), "+MAX_CYCLES=50000000"] + [f"+{k}={v}" for k, v in args.items()]
    if data:
        cmd.append(f"+DATA_HEX={(ROOT / data).resolve()}")
    out = subprocess.run(cmd, cwd=rdir, text=True, capture_output=True, timeout=3600)
    (rdir / "sim.log").write_text(out.stdout + out.stderr)
    m = RESULT_RE.search(out.stdout)
    if out.returncode or not m:
        raise RuntimeError(f"run failed {name} {stage} {arm}: {rdir/'sim.log'}")
    row = {"benchmark": name, "stage": stage, "arm": arm, "build": kind,
           **{k: args.get(k, "") for k in ("SPEC", "CKPT", "GATE", "EVSET", "HIST")},
           "cycles": int(m.group(1)), "instructions": int(m.group(2)),
           "branches": int(m.group(3)), "mispredictions": int(m.group(4)),
           "checksum": "0x" + m.group(5).lower()}
    s = STAT_RE.search(out.stdout)
    row["cond_updates"] = int(s.group(1)) if s else ""
    row["ckpt_eq_committed"] = int(s.group(2)) if s else ""
    row["spec_shifts"] = int(s.group(3)) if s else ""
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--arms", nargs="*", default=list(ARMS))
    ap.add_argument("--benchmarks", nargs="*", default=[b[0] for b in BENCHMARKS])
    ap.add_argument("--stages", nargs="*", type=int, default=[6, 7, 8])
    ap.add_argument("--out", default=str(HERE / "results.csv"))
    a = ap.parse_args()
    snapshot_canonical()
    kinds = sorted({ARMS[x][0] for x in a.arms})
    exes = {}
    with ThreadPoolExecutor(max_workers=max(1, a.jobs // 2)) as pool:
        futs = {pool.submit(build, s, k): (s, k) for s in a.stages for k in kinds}
        for f in as_completed(futs):
            exes[futs[f]] = f.result()
            print("built", futs[f], flush=True)
    benches = [b for b in BENCHMARKS if b[0] in a.benchmarks]
    rows = []
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        futs = [pool.submit(run, s, arm, b, exes[(s, ARMS[arm][0])])
                for s in a.stages for arm in a.arms for b in benches]
        for i, f in enumerate(as_completed(futs), 1):
            rows.append(f.result())
            if i % 25 == 0:
                print(f"{i}/{len(futs)} runs", flush=True)
    rows.sort(key=lambda r: (r["benchmark"], r["stage"], list(ARMS).index(r["arm"])))
    # Architectural invariants: every arm of a (benchmark, stage) must retire
    # the same instructions/branches and publish the same result word.
    by = {}
    for r in rows:
        by.setdefault((r["benchmark"], r["stage"]), set()).add(
            (r["instructions"], r["branches"], r["checksum"]))
    bad = {k: v for k, v in by.items() if len(v) != 1}
    if bad:
        raise SystemExit(f"architectural mismatch across arms: {bad}")
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", a.out, len(rows), "rows")


if __name__ == "__main__":
    main()
