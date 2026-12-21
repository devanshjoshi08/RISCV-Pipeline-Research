#!/usr/bin/env python3
"""Run the limit-study sweep with bpsim over the RTL-derived (RV32) and CVA6-derived (RV64C) traces.

Raw output: /tmp/limit_study/sweep_raw.csv (one row per trace set x workload x config).
usage: python3 sweep.py [--jobs 10] [--sets rtl cva6]
"""
import argparse, itertools, subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BPSIM = "/tmp/limit_study/bpsim"
RAW = Path("/tmp/limit_study/sweep_raw.csv")
RTL_WLS = ["coremark", "bench_branch_heavy", "huffbench", "statemate", "sglib-combined",
           "aha-mont64", "nettle-aes", "crc32", "edn", "matmult-int"]
CVA6_WLS = ["coremark", "branch_heavy", "huffbench", "statemate", "sglib-combined",
            "aha-mont64", "nettle-aes", "crc32", "edn", "matmult-int"]

TAGE = {"tage-xs": "8:4:6:8:3:24", "tage-s": "10:4:8:9:4:40", "tage-m": "12:6:10:10:4:100",
        "tage-l": "14:8:12:12:5:300", "tage-l-short": "14:8:12:12:2:40"}


def predictors():
    out = [(f"bimodal:{b}", "B") for b in (6, 8, 10, 12, 14, 16)]
    for g in (6, 8, 10, 12, 14, 16):
        for h in (2, 4, 6, 8, 10, 12, 14, 16, 20, 24, 32):
            out.append((f"gshare:{g}:{h}", "ABCDO"))
    for g in (6, 8, 10, 12, 14):
        for h in (4, 8, 12, 16, 24):
            out.append((f"tourn:{g}:{g}:{h}", "BDO"))
    for v in TAGE.values():
        out.append((f"tage:{v}", "ABCDO"))
    return out


def scenarios():
    # (label, timing, L, N, W, jalflush)
    s = [(f"K{k}", "b", k, 0, 1, 0) for k in (0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32)]
    s += [(f"L{l}", "c", l, 0, 1, 0) for l in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48)]
    s += [(f"L{l}W{w}", "c", l, 0, w, 0) for w in (2, 4) for l in (3, 8, 16, 32)]
    s += [(f"L{l}N{n}", "c", l, n, 1, 0) for n in (1, 2, 4) for l in (3, 8, 16)]
    s += [(f"L{l}N1W2", "c", l, 1, 2, 0) for l in (8, 16)]
    s += [("trace", "t", 0, 0, 1, 0), ("trace_jaldrain", "t", 0, 0, 1, 1)]
    return s


def meta_branches(path: Path) -> str:
    return dict(kv.split("=", 1) for kv in path.read_text().split())["branches"]


def job(tset, wl, trace, nbr, df, scen_chunk):
    lines = []
    for lab, tm, L, N, W, jf in scen_chunk:
        for ps, pols in predictors():
            # bimodal is policy-invariant; A/C only for the delay sweeps (K*, L*)
            for pol in pols:
                if pol in "AC" and not (lab.startswith("K") or (lab.startswith("L") and lab[1:].isdigit())):
                    continue
                lines.append(f"{tm} {L} {N} {W} 1 {df} {jf} 0 {ps} {pol} 0 0")
    r = subprocess.run([BPSIM, "limit", str(trace), nbr, str(df)], input="\n".join(lines) + "\n",
                       text=True, capture_output=True, check=True)
    labs = []
    for lab, tm, L, N, W, jf in scen_chunk:
        for ps, pols in predictors():
            for pol in pols:
                if pol in "AC" and not (lab.startswith("K") or (lab.startswith("L") and lab[1:].isdigit())):
                    continue
                labs.append(lab)
    out = r.stdout.strip().splitlines()
    assert len(out) == len(labs), (wl, len(out), len(labs))
    return [f"{tset},{wl},{lab},{line}" for lab, line in zip(labs, out)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--sets", nargs="+", default=["rtl", "cva6"])
    a = ap.parse_args()
    tasks = []
    sc = scenarios()
    chunks = [sc[i:i + 3] for i in range(0, len(sc), 3)]
    for tset in a.sets:
        wls = RTL_WLS if tset == "rtl" else CVA6_WLS
        for wl in wls:
            if tset == "rtl":
                trace = Path(f"/tmp/limit_study/traces/{wl}_7D.txt")
                nbr = meta_branches(Path(f"/tmp/limit_study/traces/{wl}_7D.meta"))
            else:
                trace = Path(f"/tmp/limit_study/cva6/{wl}_candidate.txt")
                nbr = meta_branches(Path(f"/tmp/limit_study/cva6/{wl}_candidate.meta"))
            for ch in chunks:
                tasks.append((tset, wl, trace, nbr, 2, ch))
    hdr = ("set,workload,scenario,timing,L,N,W,stallscale,dfront,jalflush,jalhist,predictor,policy,bits,"
           "branches,mispredictions,instructions,mean_unresolved,frac_unresolved,frac_hist_differs,model_cycles")
    done = 0
    with open(RAW, "w") as f, ThreadPoolExecutor(a.jobs) as ex:
        f.write(hdr + "\n")
        futs = [ex.submit(job, *t) for t in tasks]
        for fu in as_completed(futs):
            f.write("\n".join(fu.result()) + "\n"); f.flush()
            done += 1
            if done % 20 == 0:
                print(f"{done}/{len(tasks)}", flush=True)
    print("done", RAW)


if __name__ == "__main__":
    main()
